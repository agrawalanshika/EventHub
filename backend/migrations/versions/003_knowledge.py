from alembic import op

revision = "003"
down_revision = "002"


def upgrade():
    op.execute("""
    CREATE EXTENSION IF NOT EXISTS vector;
    CREATE TABLE knowledge_documents (
        id uuid PRIMARY KEY, corpus text NOT NULL CHECK(corpus IN ('demo','official')),
        filename text NOT NULL, source_hash text NOT NULL, model text NOT NULL,
        dimensions int NOT NULL CHECK(dimensions IN (384,1536)), pipeline_version int NOT NULL,
        UNIQUE(corpus,filename), UNIQUE(id,dimensions)
    );
    CREATE TABLE knowledge_chunks (
        id uuid PRIMARY KEY, document_id uuid NOT NULL, ordinal int NOT NULL CHECK(ordinal>=0),
        page int NOT NULL CHECK(page>0), text text NOT NULL CHECK(length(text)>0),
        dimensions int NOT NULL, embedding vector NOT NULL CHECK(vector_dims(embedding)=dimensions),
        UNIQUE(document_id,ordinal),
        FOREIGN KEY(document_id,dimensions) REFERENCES knowledge_documents(id,dimensions) ON DELETE CASCADE
    );
    CREATE INDEX chunks_384 ON knowledge_chunks USING hnsw ((embedding::vector(384)) vector_cosine_ops) WHERE dimensions=384;
    CREATE INDEX chunks_1536 ON knowledge_chunks USING hnsw ((embedding::vector(1536)) vector_cosine_ops) WHERE dimensions=1536;
    """)


def downgrade():
    op.execute("DROP TABLE knowledge_chunks, knowledge_documents")
