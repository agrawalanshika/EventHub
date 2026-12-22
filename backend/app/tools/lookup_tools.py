"""Read-only lookups and name resolution. Names come from the user's message and are
resolved by the server, so a model can never invent an event identifier."""

import re

from pydantic import Field
from sqlalchemy import select

from app import services as s
from app.agent.state import Result
from app.models import Event, Registration, Venue
from app.schemas import Input
from app.tools.event_tools import Clarify, summary


class Venues(Input):
    q: str = Field(default="", max_length=150)


def _norm(text):
    return re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split()


def _pick(rows, name):
    words = _norm(name)
    exact = [r for r in rows if _norm(r[0].title) == words]
    if exact:
        return exact
    return [r for r in rows if words and all(w in _norm(r[0].title) for w in words)]


def resolve_event(db, actor, name, scope, context):
    """Return an event id for a title the user typed. scope: mine | open | any."""
    name = name.strip(" ?.!\"'")
    if scope == "mine":
        rows = db.execute(
            select(Event, Registration)
            .join(Registration, Registration.event_id == Event.id)
            .filter(
                Registration.user_id == actor.id, Registration.status == "CONFIRMED"
            )
            .order_by(Event.starts_at)
        ).all()
    else:
        query = select(Event, Event.id).order_by(Event.starts_at)
        if scope == "open":
            query = query.where(Event.status == "SCHEDULED", Event.starts_at > s.now())
        rows = db.execute(query).all()
    found = _pick(rows, name)
    if scope == "any" and len(found) > 1:
        upcoming = [r for r in found if r[0].starts_at > s.now()]
        found = upcoming or found
    if not found:
        raise Clarify(
            "I couldn't find "
            + ("a registration of yours" if scope == "mine" else "an event")
            + f" called “{name}”. "
            + (
                "Say 'What am I registered for?' to see your bookings."
                if scope == "mine"
                else "Try 'Find <keyword> events' to browse."
            )
        )
    if len(found) > 1:
        events = [s.detail(db, e) for e, _ in found[:10]]
        context.update(
            ids=[str(e.id) for e in events], titles=[e.title[:100] for e in events]
        )
        lines = "\n".join(f"{i}. {summary(e)}" for i, e in enumerate(events, 1))
        raise Clarify(
            f"More than one event matches “{name}”:\n{lines}\n"
            "Reply with a number, for example 'Register me for 1'."
        )
    return str(found[0][0].id)


def search_venues(db, args):
    query = Venues.model_validate(args)
    stmt = select(Venue).filter_by(active=True).order_by(Venue.name)
    if query.q:
        stmt = stmt.where(
            Venue.name.icontains(query.q, autoescape=True)
            | Venue.location.icontains(query.q, autoescape=True)
        )
    venues = db.scalars(stmt.limit(15)).all()
    text = "\n".join(
        f"{i}. {v.name}\n    {v.location} · capacity {v.capacity}"
        for i, v in enumerate(venues, 1)
    )
    return Result(
        events=[],
        text=f"Found {len(venues)} venue{'s' if len(venues) != 1 else ''}:\n{text}"
        if venues
        else "No venues matched your search.",
    )


def my_registrations(db, actor):
    rows = db.execute(
        select(Event)
        .join(Registration, Registration.event_id == Event.id)
        .filter(Registration.user_id == actor.id, Registration.status == "CONFIRMED")
        .order_by(Event.starts_at)
        .limit(15)
    ).scalars()
    events = [s.detail(db, e) for e in rows]
    if not events:
        return Result(events=[], text="You have no active registrations.")
    lines = "\n".join(f"{i}. {summary(e)}" for i, e in enumerate(events, 1))
    return Result(
        events=events,
        text=f"You have {len(events)} active registration{'s' if len(events) != 1 else ''}:\n{lines}",
    )
