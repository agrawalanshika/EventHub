#!/bin/sh
set -e
# Compose passes POSTGRES_PASSWORD; the app reads DATABASE_URL.
if [ -n "$POSTGRES_PASSWORD" ]; then
  export DATABASE_URL="postgresql+psycopg://postgres:${POSTGRES_PASSWORD}@${DB_HOST:-db}:5432/eventhub"
fi
alembic upgrade head
python -m app.rag ingest --corpus demo
if [ "${SEED_CATALOG:-1}" = "1" ]; then
  python -c "
from sqlalchemy.orm import Session
from app.db import engine
from app.catalog import populate
with Session(engine) as db, db.begin():
    populate(db)
print('Demo catalog ready.')
"
fi
python -m app.docker_admin
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --no-access-log
