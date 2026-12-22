from hashlib import sha256

from sqlalchemy import delete, select, text

from app.models.knowledge import Chunk, Document
from app.rag.chunker import split
from app.rag.demo import PAGES, ROOT
from app.rag.embeddings import Embedder
from app.rag.loader import extract

VERSION = 2


def ingest(db, corpus, folder=None):
    if corpus not in {"demo", "official"}:
        raise ValueError("Select demo or official")
    folder = folder or ROOT / corpus
    encoder = Embedder()
    db.execute(
        text("SELECT pg_advisory_xact_lock(hashtext(:name))"),
        {"name": "eventhub-ingest-" + corpus},
    )
    updates = 0
    count = 0
    for filename in PAGES:
        raw = (folder / filename).read_bytes()
        digest = sha256(raw).hexdigest()
        doc = db.scalar(select(Document).filter_by(corpus=corpus, filename=filename))
        if doc and (
            doc.source_hash,
            doc.model,
            doc.dimensions,
            doc.pipeline_version,
        ) == (digest, encoder.model, encoder.dimensions, VERSION):
            continue
        pages = extract(raw, corpus == "demo")
        chunks = list(split(pages))
        vectors = encoder.encode([part for _, part in chunks])
        if doc:
            db.execute(delete(Chunk).where(Chunk.document_id == doc.id))
        else:
            doc = Document(corpus=corpus, filename=filename)
            db.add(doc)
        doc.source_hash = digest
        doc.model = encoder.model
        doc.dimensions = encoder.dimensions
        doc.pipeline_version = VERSION
        db.flush()
        for index, ((page, part), vector) in enumerate(
            zip(chunks, vectors, strict=True)
        ):
            db.add(
                Chunk(
                    document_id=doc.id,
                    ordinal=index,
                    page=page,
                    text=part,
                    dimensions=encoder.dimensions,
                    embedding=vector,
                )
            )
        updates += 1
        count += len(chunks)
    db.flush()
    return {
        "documents_updated": updates,
        "chunks_written": count,
        "unchanged": len(PAGES) - updates,
    }
