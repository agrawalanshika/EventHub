"""Run the browser suite against a fresh, process-owned PostgreSQL database."""

import os
import secrets
import shutil
import subprocess
from pathlib import Path
from uuid import uuid4

from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url


def prepare():
    from alembic import command
    from alembic.config import Config

    from app.catalog import populate
    from app.db import Session, engine
    from app.rag.pipeline import ingest
    from app.schemas import AdminCreate
    from app.services import create_user

    command.upgrade(Config("alembic.ini"), "head")
    with Session(engine) as db, db.begin():
        create_user(
            db,
            AdminCreate(
                name="Host",
                email="host@example.org",
                password=os.environ["E2E_PASSWORD"],
                role="ADMIN",
            ),
            bootstrap=True,
        )
        populate(db)
        ingest(db, "demo")
    engine.dispose()


def main():
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if not npm:
        raise SystemExit("npm is required")
    url = make_url(dotenv_values(".env")["TEST_DATABASE_URL"] or "")
    if (url.host, url.port, url.database) != (
        "127.0.0.1",
        55482,
        "eventhub_test",
    ) or url.query:
        raise SystemExit("Use the isolated EventHub test service")
    key = "eventhub_ui_" + uuid4().hex
    os.environ.update(
        DATABASE_URL=url.set(database=key).render_as_string(hide_password=False),
        E2E_PASSWORD=secrets.token_hex(18),
        JWT_SECRET=secrets.token_hex(48),
        NEXT_TELEMETRY_DISABLED="1",
        POLICY_CORPUS="demo",
        CHAT_MODEL="",
        EMBEDDING_MODEL="all-MiniLM-L6-v2",
        EMBEDDING_DIMENSIONS="384",
    )
    service = create_engine(url, isolation_level="AUTOCOMMIT", hide_parameters=True)
    with service.connect() as conn:
        conn.exec_driver_sql("CREATE DATABASE " + key)
        try:
            prepare()
            subprocess.run([npm, "test"], cwd=Path("../frontend"), check=True)
        finally:
            # key was generated above and CREATE succeeded in this process.
            conn.exec_driver_sql("DROP DATABASE " + key + " WITH (FORCE)")


if __name__ == "__main__":
    main()
