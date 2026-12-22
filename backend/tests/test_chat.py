from time import sleep
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session
from test_backend import call, client, create

from app.agent import nodes, provider
from app.agent.state import Plan
from app.api import chat
from app.core.config import settings
from app.db import engine
from app.models import Event
from app.models.chat import Call, Run


def send(token, message, session=None, status=200, request=None):
    headers = {"Authorization": f"Bearer {token}"}
    if request:
        headers["X-Request-ID"] = request
    r = client.post(
        "/api/chat", headers=headers, json={"message": message, "session_id": session}
    )
    assert r.status_code == status, r.text
    return r.json()


def trace(answer):
    with Session(engine) as db:
        run = db.scalar(select(Run).filter_by(id=answer["run_id"]))
        assert str(run.request_id) == answer["request_id"]
        assert run.final_response == answer["final_response"]
        return [
            c.tool
            for c in db.scalars(
                select(Call).filter_by(run_id=run.id).order_by(Call.position)
            )
        ]


def route(monkeypatch, tool, **args):
    monkeypatch.setattr(provider, "propose", lambda *_: Plan(tool=tool, arguments=args))


def test_thread(monkeypatch, admin, booking, members):
    first, second = members
    booking["title"] = "Workshop " + uuid4().hex
    create(admin, booking)
    route(monkeypatch, "search_events", q=booking["title"])
    out = send(first, "Find a workshop")
    assert trace(out) == ["search_events"] and booking["title"] in out["final_response"]
    session = out["session_id"]
    route(monkeypatch, "get_event_details")
    details = send(first, "Tell me more", session)
    assert (
        trace(details) == ["get_event_details"] and "Demo" in details["final_response"]
    )
    assert len(call("GET", "chat/sessions/" + session, first)) == 2
    assert session not in str(call("GET", "chat/sessions", second))
    call("GET", "chat/sessions/" + session, second, code=404)
    send(second, "details", session, 404)
    call("POST", "chat", body={"message": "Hi"}, code=401)


def test_confirmation(monkeypatch, admin, booking, members):
    route(monkeypatch, "create_event", **booking)
    denied = send(members[0], "Create event", status=403)
    assert trace(denied) == ["create_event"]
    draft = send(admin, "Create event")
    assert "confirm creation" in draft["final_response"]
    session = draft["session_id"]
    with Session(engine) as db:
        assert not db.scalar(select(Event).filter_by(venue_id=booking["venue_id"]))
    send(members[0], "confirm creation", session, 404)
    request = str(uuid4())
    created = send(admin, "confirm creation", session, request=request)
    assert "Created" in created["final_response"]
    assert trace(created) == ["create_event"]
    assert created == send(admin, "confirm creation", session, request=request)
    send(admin, "other", session, 409, request)
    assert "Created" not in send(admin, "confirm creation", session)["final_response"]
    with Session(engine) as db:
        assert (
            len(db.scalars(select(Event).filter_by(venue_id=booking["venue_id"])).all())
            == 1
        )


def test_missing(monkeypatch, admin):
    route(monkeypatch, "create_event", title="Demo")
    assert "venue_id" in send(admin, "Create workshop")["final_response"]
    assert (
        "Start your request" in send(admin, "Do not create anything")["final_response"]
    )
    route(monkeypatch, "get_event_details")
    assert "Which event" in send(admin, "details")["final_response"]


def test_no_match(monkeypatch, members):
    route(monkeypatch, "search_events", q=uuid4().hex)
    assert "No upcoming" in send(members[0], "find")["final_response"]


@pytest.mark.parametrize("code", [502, 503, 504])
def test_provider_failure(monkeypatch, members, code):
    monkeypatch.setattr(settings, "chat_model", "test")
    monkeypatch.setattr(settings, "chat_base_url", "http://127.0.0.1:8089/v1")

    def fake(*args, **kwargs):
        if code == 503:
            raise httpx.ConnectError("offline")
        if code == 504:
            raise httpx.ReadTimeout("expired")
        return httpx.Response(
            200,
            request=httpx.Request("POST", args[0]),
            json={"choices": [{"message": {"content": '{"tool":"sql"}'}}]},
        )

    monkeypatch.setattr(httpx, "post", fake)
    assert trace(send(members[0], "find", status=code)) == []


def test_config(monkeypatch, members):
    monkeypatch.setattr(settings, "chat_model", "")
    assert "CHAT_MODEL" in send(members[0], "find", status=503)["message"]


def test_limits(monkeypatch, admin, booking):
    booking["title"] = uuid4().hex
    create(admin, booking)
    route(monkeypatch, "search_events", q=booking["title"])
    assert trace(send(admin, "Find and give details")) == [
        "search_events",
        "get_event_details",
    ]
    monkeypatch.setattr(nodes, "MAX_CALLS", 1)
    assert trace(send(admin, "Find and give details", status=409)) == ["search_events"]


def test_timeout(monkeypatch, members):
    monkeypatch.setattr(chat, "TURN_SECONDS", 0.1)
    monkeypatch.setattr(provider, "propose", lambda *_: sleep(0.3))
    assert trace(send(members[0], "search", status=504)) == []


def test_completion_contract(monkeypatch, members):
    monkeypatch.setattr(settings, "chat_model", "test")
    monkeypatch.setattr(settings, "chat_base_url", "http://127.0.0.1:8089/v1")

    def fake(url, **kwargs):
        assert url == "http://127.0.0.1:8089/v1/chat/completions"
        assert kwargs["json"]["model"] == "test"
        assert kwargs["json"]["messages"][1]["role"] == "user"
        assert kwargs["json"]["response_format"] == {"type": "json_object"}
        plan = Plan(tool="search_events", arguments={"q": uuid4().hex, "weekend": True})
        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"choices": [{"message": {"content": plan.model_dump_json()}}]},
        )

    monkeypatch.setattr(httpx, "post", fake)
    answer = send(members[0], "Which workshops are coming up this weekend?")
    assert trace(answer) == ["search_events"]
    assert "No upcoming" in answer["final_response"]


@pytest.mark.parametrize(
    "text",
    [
        "All set, Anshi - your registration has been cancelled.",
        "I'll look into it right away.",
        "Let's double-check that the cancellation went through.",
        "I can re-process it for you.",
    ],
)
def test_reply_cannot_claim_actions(text):
    from app.agent.provider import CLAIM

    assert CLAIM.search(text)


def test_registration_by_name(admin, booking, members):
    booking["title"] = "Clay " + uuid4().hex
    create(admin, booking)
    member = members[0]
    out = send(member, f"Register me for {booking['title']}")
    assert trace(out) == ["check_venue_availability", "register_participant"]
    assert out["final_response"].startswith("Registered for")
    mine = send(member, "What am I registered for?", out["session_id"])
    assert trace(mine) == ["my_registrations"]
    assert booking["title"] in mine["final_response"]
    gone = send(member, f"Cancel my registeration for {booking['title']}?")
    assert trace(gone) == ["cancel_registration"]
    assert gone["final_response"].startswith("Cancelled registration")
    again = send(member, f"Cancel my registration for {booking['title']}")
    assert trace(again) == [] and "couldn't find" in again["final_response"]


def test_unknown_name_never_registers(admin, members):
    out = send(members[0], "Register me for Nonexistent " + uuid4().hex)
    assert trace(out) == [] and "couldn't find" in out["final_response"]


def test_details_and_venues(monkeypatch, admin, booking, members):
    booking["title"] = "Pottery " + uuid4().hex
    create(admin, booking)
    route(monkeypatch, "get_event_details", event_name=booking["title"])
    details = send(members[0], "Where is " + booking["title"])
    assert trace(details) == ["get_event_details"]
    assert "Demo" in details["final_response"]
    venue = call(
        "POST",
        "venues",
        admin,
        {"name": "Hall " + uuid4().hex[:8], "capacity": 50, "location": "Pune"},
    )
    route(monkeypatch, "search_venues", q=venue["name"])
    found = send(members[0], "Which venues are there?")
    assert trace(found) == ["search_venues"]
    assert (
        venue["name"] in found["final_response"] and "Pune" in found["final_response"]
    )


def test_rename_and_delete_session(monkeypatch, members):
    route(monkeypatch, "clarify")
    first, second = members
    out = send(first, "Hello there")
    key = out["session_id"]
    listed = call("GET", "chat/sessions", first)
    mine = next(s for s in listed if s["session_id"] == key)
    assert mine["title"] == "Hello there" and not mine["custom_title"]
    renamed = call(
        "PATCH", "chat/sessions/" + key, first, {"title": "  Pottery plans  "}
    )
    assert renamed["title"] == "Pottery plans"
    listed = call("GET", "chat/sessions", first)
    assert next(s for s in listed if s["session_id"] == key)["title"] == "Pottery plans"
    for bad in ({"title": "   "}, {"title": "x" * 61}, {"title": "ok", "extra": 1}):
        assert (
            client.patch(
                "/api/chat/sessions/" + key,
                headers={"Authorization": f"Bearer {first}"},
                json=bad,
            ).status_code
            == 422
        )
    # Another member can neither rename nor delete it.
    for verb, body in (("PATCH", {"title": "mine now"}), ("DELETE", None)):
        r = client.request(
            verb,
            "/api/chat/sessions/" + key,
            headers={"Authorization": f"Bearer {second}"},
            json=body,
        )
        assert r.status_code == 404
    assert call("DELETE", "chat/sessions/" + key, first)["deleted"] is True
    assert key not in [s["session_id"] for s in call("GET", "chat/sessions", first)]
    for r in (
        client.get(
            "/api/chat/sessions/" + key, headers={"Authorization": f"Bearer {first}"}
        ),
        client.post(
            "/api/chat",
            headers={"Authorization": f"Bearer {first}"},
            json={"message": "still there?", "session_id": key},
        ),
    ):
        assert r.status_code == 404
