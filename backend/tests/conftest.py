import os

import pytest
from alembic import command
from alembic.config import Config
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

config = dotenv_values()
url = os.getenv("TEST_DATABASE_URL") or config["TEST_DATABASE_URL"]
target = make_url(url)
if (
    target.database != "eventhub_test"
    or target.host != "127.0.0.1"
    or target.port != 55482
    or target.query
    or target.database
    == make_url(os.getenv("DATABASE_URL") or config["DATABASE_URL"]).database
):
    raise RuntimeError("Tests require the isolated local eventhub_test database")
os.environ["DATABASE_URL"] = url
command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture(scope="session")
def admin():
    from test_backend import account

    return account(True)


@pytest.fixture(scope="session")
def members():
    from test_backend import account

    return account(), account()


hall = {"name": "Lab", "location": "A", "capacity": 5}


@pytest.fixture
def booking(admin):
    from test_backend import call, datetime, timedelta, zone

    v = call("POST", "venues", admin, hall)
    start = datetime.now(zone).replace(microsecond=0) + timedelta(days=4)
    return {
        "title": "AI workshop",
        "description": "Demo",
        "venue_id": v["id"],
        "capacity": 2,
        "starts_at": start.isoformat(),
        "ends_at": (start + timedelta(hours=1)).isoformat(),
        "date": start.date().isoformat(),
        "time": start.time().isoformat(),
        "timezone": zone.key,
    }


@pytest.fixture(autouse=True)
def no_reply_model(request, monkeypatch):
    """Tests never reach a real model for reply wording; use the fixed text."""
    if request.node.get_closest_marker("reply_model"):
        return
    from app.agent import provider

    monkeypatch.setattr(provider, "compose", lambda *_a, **_k: None)
