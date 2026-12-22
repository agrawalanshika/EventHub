from uuid import UUID

from pgvector.sqlalchemy import Vector
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class Document(Base):
    __tablename__ = "knowledge_documents"
    corpus: Mapped[str]
    filename: Mapped[str]
    source_hash: Mapped[str]
    model: Mapped[str]
    dimensions: Mapped[int]
    pipeline_version: Mapped[int]


class Chunk(Base):
    __tablename__ = "knowledge_chunks"
    document_id: Mapped[UUID]
    ordinal: Mapped[int]
    page: Mapped[int]
    text: Mapped[str]
    dimensions: Mapped[int]
    embedding: Mapped[list[float]] = mapped_column(Vector())
