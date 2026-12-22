from dataclasses import dataclass

from pgvector.sqlalchemy import Vector
from sqlalchemy import cast, literal_column, select

from app.models.knowledge import Chunk, Document
from app.rag.embeddings import Embedder
from app.rag.pipeline import VERSION


@dataclass(frozen=True)
class Evidence:
    filename: str
    page: int
    text: str
    score: float
    corpus: str


def retrieve(db, question, corpus, limit=4):
    if (
        not question.strip()
        or corpus not in {"demo", "official"}
        or not 1 <= limit <= 10
    ):
        raise ValueError("Invalid query, corpus or limit")
    encoder = Embedder()
    dims = encoder.dimensions
    vector = encoder.encode([question])[0]
    distance = cast(Chunk.embedding, Vector(dims)).cosine_distance(vector)
    query = (
        select(Document.filename, Chunk.page, Chunk.text, distance)
        .join(Document, Document.id == Chunk.document_id)
        .where(
            Document.corpus == corpus,
            Document.model == encoder.model,
            Document.pipeline_version == VERSION,
            Chunk.dimensions == literal_column(str(dims)),
        )
        .order_by(distance)
        .limit(limit)
    )
    return [
        Evidence(name, page, part, 1 - float(dist), corpus)
        for name, page, part, dist in db.execute(query)
    ]
