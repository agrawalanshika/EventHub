import re
from datetime import date as Day
from datetime import datetime, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from pydantic import Field, ValidationError
from sqlalchemy import select

from app import services as s
from app.agent.state import Result
from app.core.config import zone
from app.core.security import require_admin
from app.models import Event, Venue
from app.schemas import EventInput, Input


class Search(Input):
    q: str = Field(default="", max_length=150)
    date: Day | None = None
    date_to: Day | None = None
    weekend: bool = False
    venue_id: UUID | None = None
    venue: str | None = Field(default=None, max_length=100)
    category: str | None = Field(default=None, max_length=30)


class Details(Input):
    event_id: UUID | None = None
    position: int | None = Field(default=None, ge=1)


class Clarify(Exception):
    pass


def describe(e):
    return f"{e.title} ({e.id}) — {e.date} {e.time} {e.timezone}, {e.status}, {e.remaining} seat{'s' if e.remaining != 1 else ''} left"


def summary(e):
    seats = f"{e.remaining} seat{'s' if e.remaining != 1 else ''} left"
    return f"{e.title}\n    {e.date} {e.time} ({e.timezone}) · {seats}"


def search_events(db, query: Search):
    current = s.now().astimezone(zone)
    weekend = current.date() + timedelta(days=5 - current.weekday())
    venue_ids = [query.venue_id]
    if query.venue:
        venue_ids = db.scalars(
            select(Venue.id).where(
                Venue.name.icontains(query.venue, autoescape=True)
                | Venue.location.icontains(query.venue, autoescape=True)
            )
        ).all()
    events = [
        e
        for venue_id in venue_ids
        for e in s.search_events(
            db,
            q=query.q,
            date=None if query.date_to else query.date,
            venue_id=venue_id,
            status="SCHEDULED",
        )
    ]
    events.sort(key=lambda e: e.starts_at)

    def local(e):
        return e.starts_at.astimezone(zone).date()

    events = [
        e
        for e in events
        if e.starts_at > current
        and (not query.weekend or weekend <= local(e) < weekend + timedelta(days=2))
        and (
            not query.date_to
            or (query.date or current.date()) <= local(e) <= query.date_to
        )
        and (not query.category or e.category.lower() == query.category.lower())
    ][:10]
    return Result(
        events=events,
        text=(
            f"Found {len(events)} upcoming event{'s' if len(events) != 1 else ''}:\n"
            + "\n".join(f"{i}. {summary(e)}" for i, e in enumerate(events, 1))
            if events
            else "No upcoming events matched your search."
        ),
    )


def get_event_details(db, args: Details, context, message):
    ids = context.get("ids", [])
    key = args.event_id
    if key and str(key) not in message.lower() and str(key) not in ids:
        raise Clarify("Please supply the event ID.")
    if not key:
        if args.position is not None and args.position <= len(ids):
            key = UUID(ids[args.position - 1])
        elif args.position is None and len(ids) == 1:
            key = UUID(ids[0])
        else:
            raise Clarify(
                "Which event? Give its ID or select a number from the search results."
            )
    event = s.detail(db, s.get(db, Event, key))
    return Result(
        events=[event],
        text=f"{describe(event)}. {event.description}. Ends {event.ends_at.isoformat()}. Venue {event.venue_id}. Capacity {event.capacity}.",
    )


def create_event(db, actor, args, message, context):
    require_admin(actor)
    confirm = message.strip().lower() == "confirm creation"
    if not confirm and not re.match(
        r"^(?:please\s+)?(?:create|schedule|add|organize)\b", message, re.IGNORECASE
    ):
        raise Clarify("Start your request with Create event to schedule an event.")
    draft = context.get("draft") if confirm else args
    if not draft:
        raise Clarify(
            "Provide a title, description, venue ID, capacity, start and end with UTC offsets."
        )
    fields = dict(draft)
    required = {"title", "description", "venue_id", "capacity", "starts_at", "ends_at"}
    missing = required - fields.keys()
    if missing:
        raise Clarify(
            "Please repeat your creation request including "
            + ", ".join(sorted(missing))
            + "."
        )
    try:
        start = datetime.fromisoformat(str(fields["starts_at"])).astimezone(
            ZoneInfo(fields.get("timezone", zone.key))
        )
        fields.setdefault("date", start.date())
        fields.setdefault("time", start.time())
        data = EventInput.model_validate(fields)
    except (TypeError, ValueError, KeyError, OverflowError):
        raise Clarify(
            "Check the event fields, timezone and start/end offsets."
        ) from None
    if not confirm:
        context["draft"] = data.model_dump(mode="json")
        raise Clarify(
            f"Review {data.title}: {data.description}. Venue {data.venue_id}, capacity {data.capacity}, {data.starts_at.isoformat()} to {data.ends_at.isoformat()} ({data.timezone}). Reply 'confirm creation' to save."
        )
    event = s.schedule(db, actor, data)
    context.pop("draft", None)
    return Result(events=[event], text="Created " + describe(event))


def execute(db, actor, plan, message, context):
    from app.tools.management import manage
    from app.tools.registration_tools import change_registration
    from app.tools.venue_tools import check_venue_availability

    try:
        if plan.tool in {"update_event", "cancel_event"}:
            return manage(db, actor, plan, message, context)
        if plan.tool == "check_venue_availability":
            return check_venue_availability(db, plan.arguments)
        if plan.tool in {"register_participant", "cancel_registration"}:
            return change_registration(
                db, actor, plan.arguments, plan.tool == "cancel_registration"
            )
        if plan.tool == "search_venues":
            from app.tools.lookup_tools import search_venues

            return search_venues(db, plan.arguments)
        if plan.tool == "my_registrations":
            from app.tools.lookup_tools import my_registrations

            return my_registrations(db, actor)
        if plan.tool == "search_events":
            return search_events(db, Search.model_validate(plan.arguments))
        if plan.tool == "get_event_details":
            return get_event_details(
                db, Details.model_validate(plan.arguments), context, message
            )
        if plan.tool == "create_event":
            return create_event(db, actor, plan.arguments, message, context)
    except ValidationError:
        raise Clarify(
            "Check the event fields, IDs and times with UTC offsets."
        ) from None
    raise HTTPException(422, "Unsupported tool.")
