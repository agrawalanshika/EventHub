from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Barrier
from uuid import uuid4

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import services as s
from app.cli import seed
from app.core.config import zone
from app.core.security import secret
from app.db import engine
from app.main import app
from app.models import Audit, User
from app.schemas import AdminCreate

client = TestClient(app)
password = "test-only-" + uuid4().hex


def call(method, path, token="", body=None, code=200, params=None):
    response = client.request(
        method,
        "/api/" + path,
        headers={"Authorization": "Bearer " + token} if token else {},
        json=body,
        params=params,
    )
    assert response.status_code == code, (
        path,
        response.status_code,
        response.json().get("message")
        if code == 200 and isinstance(response.json(), dict)
        else "",
    )
    return response.json()


def account(admin=False):
    data = {"email": uuid4().hex + "@example.org", "password": password, "name": "Test"}
    if admin:
        with Session(engine) as db, db.begin():
            actor = db.scalar(select(User).filter_by(role="ADMIN", active=True))
            if actor:
                return jwt.encode(
                    {
                        "sub": str(actor.id),
                        "exp": datetime.now(zone) + timedelta(minutes=10),
                    },
                    secret,
                    algorithm="HS256",
                )
            else:
                s.create_user(db, AdminCreate(**data, role="ADMIN"), bootstrap=True)
    else:
        assert call("POST", "auth/register", body=data)["role"] == "USER"
    return call(
        "POST", "auth/login", body={"email": data["email"], "password": password}
    )["access_token"]


hall = {"name": "Lab", "location": "A", "capacity": 5}


def create(admin, booking):
    return "events/" + call("POST", "events", admin, booking)["id"]


def test_health():
    for path in ("/health", "/ready", "/openapi.json"):
        assert client.get(path).status_code == 200


def test_access(admin, members, booking):
    user = members[0]
    me = call("GET", "auth/me", user)
    assert "password_hash" not in me
    call("GET", "events", code=401)
    call("POST", "events", user, booking, 403)
    call("POST", "venues", user, hall, 403)
    call("GET", "users", user, code=403)
    call(
        "POST",
        "auth/register",
        body={"email": me["email"], "name": "x", "password": password, "role": "ADMIN"},
        code=422,
    )
    call(
        "POST",
        "auth/register",
        body={"email": me["email"].upper(), "name": "x", "password": password},
        code=409,
    )
    call(
        "POST",
        "auth/login",
        body={"email": me["email"], "password": password + "x"},
        code=401,
    )
    expired = jwt.encode({"sub": me["id"], "exp": 1}, secret, algorithm="HS256")
    call("GET", "auth/me", expired, code=401)
    assert (
        call("PUT", "auth/me", user, {"email": me["email"], "name": "New"})["name"]
        == "New"
    )


def test_admin(admin):
    path = "users/" + call("GET", "auth/me", admin)["id"]
    call("DELETE", path, admin, code=409)
    assert call("GET", path, admin)["active"]
    data = {"name": "Friend", "email": uuid4().hex + "@example.org", "role": "USER"}
    obj = call("POST", "users", admin, dict(data, password=password))
    key = "users/" + obj["id"]
    assert obj in call("GET", "users", admin)
    token = call(
        "POST", "auth/login", body={"email": obj["email"], "password": password}
    )["access_token"]
    call("PUT", key, admin, dict(data, active=True, role="ADMIN"))
    call("GET", "users", token)
    call("PUT", key, admin, dict(data, active=True))
    call("GET", "users", token, code=403)
    call("DELETE", key, admin)
    call("GET", "auth/me", token, code=401)


def test_schedule(admin, members, booking):
    u = members[0]
    key = create(admin, booking)
    v = "venues/" + booking["venue_id"]
    assert call("GET", v, u) in call("GET", "venues", u)
    times = {k: booking[k] for k in ("starts_at", "ends_at")}
    assert not call("GET", v + "/availability", u, params=times)["available"]
    call("POST", "events", admin, booking, 409)
    call("PUT", key, admin, booking)
    call("PUT", v, admin, dict(hall, capacity=1), 409)
    call("PUT", v, admin, hall)
    call("DELETE", v, admin, code=409)
    next_start = datetime.fromisoformat(booking["ends_at"])
    adjacent = dict(
        booking,
        starts_at=next_start.isoformat(),
        date=str(next_start.date()),
        time=str(next_start.time()),
        ends_at=(next_start + timedelta(hours=1)).isoformat(),
    )
    other = create(admin, adjacent)
    assert call("GET", key, u) in call(
        "GET",
        "events",
        u,
        params={
            "q": "workshop",
            "venue_id": booking["venue_id"],
            "date": booking["date"],
        },
    )
    call("DELETE", key, u, code=403)
    call("DELETE", key, admin)
    call("DELETE", other, admin)
    assert call("GET", v + "/availability", u, params=times)["available"]
    assert not call("DELETE", v, admin)["active"]
    call("POST", "events", admin, booking, 409)


@pytest.mark.parametrize(
    "field,value,code",
    [
        ("capacity", 0, 422),
        ("capacity", 6, 409),
        ("timezone", "invalid", 422),
        ("starts_at", "2026-01-01T12:00:00", 422),
        ("venue_id", str(uuid4()), 404),
    ],
)
def test_invalid(admin, booking, field, value, code):
    call("POST", "events", admin, {**booking, field: value}, code)
    call("POST", "events", admin, dict(booking, ends_at=booking["starts_at"]), 422)


def test_lifecycle(admin, members, booking):
    u, v = members
    key = create(admin, booking)
    seat = key + "/register"
    roster = key + "/registrations"
    row = call("POST", seat, u)
    call("POST", seat, u, code=409)
    call("DELETE", seat, v, code=404)
    call("GET", roster, u, code=403)
    assert row not in call("GET", "registrations/me", v)
    assert call("DELETE", seat, u)["status"] == "CANCELLED"
    assert call("POST", seat, u)["id"] != row["id"]
    call("POST", seat, v)
    call("PUT", key, admin, dict(booking, capacity=1), 409)
    assert call("GET", "stats", u)["registrations"] >= 1
    call("DELETE", key, admin)
    assert sorted(x["status"] for x in call("GET", roster, admin)) == [
        "CANCELLED",
        "EVENT_CANCELLED",
        "EVENT_CANCELLED",
    ]
    call("POST", seat, u, code=409)
    assert (
        len(
            call(
                "GET",
                "registrations/me",
                u,
                params={"event_id": row["event_id"], "status": "EVENT_CANCELLED"},
            )
        )
        == 1
    )


def test_last_seat(admin, members, booking):
    key = create(admin, dict(booking, capacity=1))
    barrier = Barrier(2)

    def race(token):
        barrier.wait(timeout=10)
        return client.post(
            "/api/" + key + "/register", headers={"Authorization": "Bearer " + token}
        ).status_code

    with ThreadPoolExecutor(2) as pool:
        assert sorted(pool.map(race, members)) == [200, 409]
    assert len(call("GET", key + "/registrations", admin)) == 1
    assert call("GET", key, admin)["remaining"] == 0


def test_past(admin, members, booking, monkeypatch):
    key = create(admin, booking)
    monkeypatch.setattr(s, "now", lambda: datetime.now(zone) + timedelta(days=6))
    call("POST", key + "/register", members[0], code=409)
    assert call("GET", key, admin)["status"] == "COMPLETED"


def test_rollback(admin, members, booking, monkeypatch):
    key = create(admin, booking)
    call("POST", key + "/register", members[0])
    original = s.save

    def fail(*args):
        original(*args)
        raise RuntimeError("forced rollback")

    monkeypatch.setattr(s, "save", fail)
    with pytest.raises(RuntimeError):
        call("DELETE", key, admin)
    assert call("GET", key, admin)["status"] == "SCHEDULED"
    assert call("GET", key + "/registrations", admin)[0]["status"] == "CONFIRMED"


def test_seed(admin):
    with Session(engine) as db, db.begin():
        actor = db.scalar(select(User).filter_by(role="ADMIN", active=True))
        seed(db, actor)
        seed(db, actor)
        assert db.scalar(select(Audit).filter_by(action="event created"))
    assert call("GET", "events", admin, params={"q": "AI Workshop"})
