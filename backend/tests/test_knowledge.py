from hashlib import sha256

import httpx
import pytest
from pydantic import SecretStr
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db import engine
from app.models.knowledge import Chunk, Document
from app.rag.answers import INSUFFICIENT, answer
from app.rag.chunker import split
from app.rag.demo import PAGES, generate
from app.rag.embeddings import LOCAL, Embedder
from app.rag.loader import extract
from app.rag.pipeline import ingest
from app.rag.retriever import retrieve


@pytest.fixture
def db(monkeypatch):
    monkeypatch.setattr(settings, "embedding_model", LOCAL)
    monkeypatch.setattr(settings, "embedding_dimensions", 384)
    with Session(engine) as session:
        yield session
        session.rollback()


@pytest.fixture
def corpus(db, tmp_path):
    generate(tmp_path)
    ingest(db, "demo", tmp_path)
    return tmp_path


def test_repeat_replace(db, corpus, monkeypatch):
    def rows():
        return db.execute(
            select(Document.filename, Chunk.id, Chunk.text)
            .join(Chunk, Chunk.document_id == Document.id)
            .where(Document.corpus == "demo")
            .order_by(Document.filename, Chunk.ordinal)
        ).all()

    original = rows()
    assert len(original) == 12
    generate(corpus)
    assert ingest(db, "demo", corpus) == {
        "documents_updated": 0,
        "chunks_written": 0,
        "unchanged": 6,
    }
    assert original == rows()
    monkeypatch.setitem(
        PAGES,
        "attendance_policy.pdf",
        [("Updated attendance", "Use the west entrance and go to the welcome desk.")],
    )
    generate(corpus)
    assert ingest(db, "demo", corpus)["documents_updated"] == 1
    new = rows()
    assert len(new) == 11 and "west entrance" in new[0][2]
    assert original[2:] == new[1:]
    assert not {x[1] for x in original[:2]}.intersection(x[1] for x in new)
    doc = db.scalar(
        select(Document).filter_by(filename="attendance_policy.pdf", corpus="demo")
    )
    assert doc.source_hash == sha256((corpus / doc.filename).read_bytes()).hexdigest()
    assert doc.dimensions == 384 and doc.model == LOCAL


def test_corrupt_batch(db, corpus, monkeypatch):
    old = db.scalar(
        select(Document.source_hash).filter_by(
            filename="event_policy.pdf", corpus="demo"
        )
    )
    monkeypatch.setitem(
        PAGES,
        "event_policy.pdf",
        [("New content", "Organizers can schedule a new session.")],
    )
    generate(corpus)
    (corpus / "faq.pdf").write_bytes(b"broken")
    with pytest.raises(ValueError, match="Not a PDF"), db.begin_nested():
        ingest(db, "demo", corpus)
    assert (
        db.scalar(
            select(Document.source_hash).filter_by(
                filename="event_policy.pdf", corpus="demo"
            )
        )
        == old
    )


def test_separation_and_index(db, corpus):
    with pytest.raises(ValueError, match="corpus"):
        ingest(db, "official", corpus)
    assert not retrieve(db, "How do I register?", "official")
    assert (
        db.scalar(
            text(
                "SELECT count(*) FROM pg_indexes WHERE tablename='knowledge_chunks' AND indexdef LIKE '%USING hnsw%'"
            )
        )
        == 2
    )
    assert db.scalar(select(func.vector_dims(Chunk.embedding)).limit(1)) == 384


def test_overlap():
    chunks = list(split([(1, "one two three four five six"), (2, "next page")], 4, 2))
    assert chunks == [
        (1, "one two three four"),
        (1, "three four five six"),
        (2, "next page"),
    ]
    with pytest.raises(ValueError):
        list(split([(1, "bad")], 2, 2))


def test_configuration(db, monkeypatch):
    monkeypatch.setattr(settings, "embedding_dimensions", 1536)
    with pytest.raises(ValueError, match="384"):
        Embedder()
    monkeypatch.setattr(settings, "embedding_model", "text-embedding-3-small")
    monkeypatch.setattr(settings, "openai_api_key", SecretStr(""))
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        Embedder()


def test_real_embeddings(db, corpus):
    cases = [
        ("Who can create an event?", "event_policy.pdf", 1),
        ("How many seats can I reserve per workshop?", "registration_policy.pdf", 1),
        ("What is the cancellation policy?", "cancellation_policy.pdf", 1),
        ("Are overlapping room bookings allowed?", "venue_policy.pdf", 2),
        ("What do I need to bring to check in?", "attendance_policy.pdf", 1),
        ("How do I change my email?", "faq.pdf", 2),
    ]
    for question, filename, page in cases:
        hits = retrieve(db, question, "demo")
        assert hits[0].filename == filename and hits[0].page == page
        assert hits[0].score >= hits[1].score
        result = answer(db, question, "demo")
        assert result.citations == [{"filename": filename, "page": page}], question
        source = dict(extract((corpus / filename).read_bytes(), True))
        assert source[page] in result.text and f"{filename}, p. {page}" in result.text
    for question in [
        "What is the weather on Mars?",
        "Is parking free at the event?",
        "How do I cook pasta?",
    ]:
        result = answer(db, question, "demo")
        assert result.text == INSUFFICIENT and not result.citations


def test_optional_selector(db, corpus, monkeypatch):
    monkeypatch.setattr(settings, "chat_model", "test")
    monkeypatch.setattr(settings, "chat_base_url", "http://localhost:8089/v1")
    question = "What is the cancellation policy?"
    for value in ['{"index":0}', '{"index":99}', '{"text":"invented"}']:

        def fake(url, *args, content=value, **kwargs):
            return httpx.Response(
                200,
                request=httpx.Request("POST", url),
                json={"choices": [{"message": {"content": content}}]},
            )

        monkeypatch.setattr(httpx, "post", fake)
        result = answer(db, question, "demo", use_chat=True)
        assert bool(result.citations) == (value == '{"index":0}')
        assert "invented" not in result.text


def test_blank_page():
    from io import BytesIO

    from pypdf import PdfWriter

    pdf = PdfWriter()
    pdf.add_blank_page(width=500, height=600)
    buffer = BytesIO()
    pdf.write(buffer)
    with pytest.raises(ValueError, match="Unreadable text"):
        extract(buffer.getvalue(), False)


def test_wrong_vector_shape(db, monkeypatch):
    import numpy as np

    from app.rag import embeddings

    monkeypatch.setattr(
        embeddings, "local_vectors", lambda batch: np.ones((len(batch), 128))
    )
    with pytest.raises(ValueError, match="shape"):
        Embedder().encode(["test"])
