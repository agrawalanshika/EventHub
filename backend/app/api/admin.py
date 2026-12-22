from datetime import timedelta
from typing import Annotated
from uuid import UUID
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Query
from sqlalchemy import case, func, select, text

from app import services as s
from app.core.config import settings, zone
from app.core.security import DB, Actor, require_admin
from app.models import Event, Registration, User, Venue
from app.models.chat import Run, Thread

router = APIRouter()


def state(e):
    if e.status == "CANCELLED":
        return "cancelled"
    return "completed" if e.ends_at <= s.now() else "upcoming"


@router.get("/admin/overview")
def overview(actor: Actor, db: DB, days: Annotated[int, Query(ge=1, le=365)] = 30):
    require_admin(actor)
    now = s.now()
    today = now.astimezone(zone).date()
    first = today - timedelta(days=days - 1)
    since = now - timedelta(days=days)
    confirmed = Registration.status == "CONFIRMED"
    live = (Event.status == "SCHEDULED") & (Event.ends_at > now)

    users = db.execute(
        select(
            func.count(),
            func.count().filter(User.active),
            func.count().filter(User.role == "ADMIN"),
        )
    ).one()
    by_status = dict(
        db.execute(
            select(Registration.status, func.count()).group_by(Registration.status)
        ).all()
    )
    seats = db.execute(
        select(
            func.coalesce(func.sum(Event.capacity), 0),
            func.coalesce(
                func.sum(
                    select(func.count())
                    .where(Registration.event_id == Event.id, confirmed)
                    .scalar_subquery()
                ),
                0,
            ),
        ).where(live)
    ).one()
    event_counts = db.execute(
        select(
            func.count().filter(live),
            func.count().filter((Event.status == "SCHEDULED") & (Event.ends_at <= now)),
            func.count().filter(Event.status == "CANCELLED"),
        )
    ).one()
    day = func.date(func.timezone(settings.event_timezone, Registration.registered_at))
    per_day = {
        d: (made_n, active_n)
        for d, made_n, active_n in db.execute(
            select(day, func.count(), func.count().filter(confirmed))
            .where(day >= first)
            .group_by(day)
        )
    }
    series = []
    for i in range(days):
        d = first + timedelta(days=i)
        made_n, active_n = per_day.get(d, (0, 0))
        series.append({"date": d.isoformat(), "made": made_n, "active": active_n})

    booked = (
        select(func.count())
        .where(Registration.event_id == Event.id, confirmed)
        .scalar_subquery()
    )
    rows = db.execute(
        select(Event, Venue.name, booked)
        .join(Venue, Venue.id == Event.venue_id)
        .order_by(Event.starts_at)
    ).all()
    events = [
        {
            "id": e.id,
            "title": e.title,
            "category": e.category,
            "venue": venue,
            "starts_at": e.starts_at,
            "date": e.starts_at.astimezone(ZoneInfo(e.timezone)).date(),
            "time": e.starts_at.astimezone(ZoneInfo(e.timezone)).strftime("%H:%M"),
            "timezone": e.timezone,
            "state": state(e),
            "capacity": e.capacity,
            "registered": count,
        }
        for e, venue, count in rows
    ]
    upcoming = [e for e in events if e["state"] == "upcoming"]
    past = [e for e in events if e["state"] != "upcoming"][::-1]
    categories: dict[str, dict] = {}
    for e in events:
        if e["state"] == "cancelled":
            continue
        row = categories.setdefault(e["category"], {"events": 0, "registrations": 0})
        row["events"] += 1
        row["registrations"] += e["registered"]
    venues = [
        {
            "name": v.name,
            "location": v.location,
            "capacity": v.capacity,
            "upcoming_events": sum(1 for e in upcoming if e["venue"] == v.name),
            "registrations": sum(
                e["registered"] for e in upcoming if e["venue"] == v.name
            ),
        }
        for v in db.scalars(select(Venue).filter_by(active=True).order_by(Venue.name))
    ]
    recent = db.execute(
        select(
            Registration.registered_at,
            Registration.status,
            User.name,
            User.email,
            Event.id,
            Event.title,
        )
        .join(User, User.id == Registration.user_id)
        .join(Event, Event.id == Registration.event_id)
        .order_by(Registration.registered_at.desc())
        .limit(15)
    ).all()
    runs = db.execute(
        select(
            func.count(),
            func.count().filter(Run.status == "failed"),
            func.coalesce(func.avg(Run.latency_ms).filter(Run.status != "running"), 0),
        ).where(Run.started_at >= since)
    ).one()
    intents = db.execute(
        select(Run.intent, func.count())
        .where(Run.started_at >= since)
        .group_by(Run.intent)
        .order_by(func.count().desc())
        .limit(8)
    ).all()
    return {
        "generated_at": now,
        "days": days,
        "totals": {
            "users": users[0],
            "active_users": users[1],
            "admins": users[2],
            "venues": len(venues),
            "upcoming_events": event_counts[0],
            "completed_events": event_counts[1],
            "cancelled_events": event_counts[2],
            "confirmed": by_status.get("CONFIRMED", 0),
            "cancelled": by_status.get("CANCELLED", 0),
            "event_cancelled": by_status.get("EVENT_CANCELLED", 0),
            "upcoming_capacity": int(seats[0]),
            "upcoming_booked": int(seats[1]),
            "bookmarks": db.scalar(text("SELECT count(*) FROM bookmarks")) or 0,
        },
        "registrations_by_day": series,
        "events": upcoming + past[:30],
        "categories": sorted(
            ({"category": k, **v} for k, v in categories.items()),
            key=lambda r: -r["registrations"],
        ),
        "venues": venues,
        "recent_registrations": [
            {
                "registered_at": r[0],
                "status": r[1],
                "name": r[2],
                "email": r[3],
                "event_id": r[4],
                "event": r[5],
            }
            for r in recent
        ],
        "assistant": {
            "chats": db.scalar(select(func.count()).select_from(Thread)) or 0,
            "messages": runs[0],
            "failed": runs[1],
            "avg_latency_ms": round(float(runs[2])),
            "intents": [{"intent": i, "count": n} for i, n in intents],
        },
    }


@router.get("/admin/events/{id}/attendees")
def attendees(id: UUID, actor: Actor, db: DB):
    require_admin(actor)
    s.get(db, Event, id)
    rows = db.execute(
        select(User.name, User.email, Registration.status, Registration.registered_at)
        .join(Registration, Registration.user_id == User.id)
        .where(Registration.event_id == id)
        .order_by(
            case((Registration.status == "CONFIRMED", 0), else_=1),
            Registration.registered_at,
        )
    ).all()
    return [
        {"name": n, "email": e, "status": st, "registered_at": at}
        for n, e, st, at in rows
    ]
