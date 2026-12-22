from datetime import UTC, datetime
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import Date, func, select, text, update
from sqlalchemy.orm import Session

from app.core.security import hasher, require_admin
from app.models import Audit, Event, Registration, User, Venue
from app.schemas import AdminCreate, AdminEdit, EventOut
from app.services.notifications import enqueue


def now():
    return datetime.now(UTC)


def check(condition, message):
    if not condition:
        raise HTTPException(409, message)


def get(db: Session, model, key, lock=False):
    obj = db.get(model, key, with_for_update=lock, populate_existing=lock)
    if obj is None:
        raise HTTPException(404, "Record not found")
    return obj


def save(db: Session, obj, actor=None, action=""):
    db.add(obj)
    db.flush()
    if actor:
        db.add(
            Audit(
                actor_id=actor.id,
                target_id=obj.id,
                action=action,
                timestamp=now(),
                summary=obj.__tablename__,
            )
        )
        db.flush()
    if isinstance(obj, Event):
        enqueue(db, action, obj.id)
    if isinstance(obj, Registration):
        enqueue(db, "registration " + obj.status.lower(), obj.id)
    return obj


def create_user(db, data, actor=None, bootstrap=False):
    role = "USER"
    if isinstance(data, AdminCreate):
        if bootstrap:
            db.execute(text("SELECT pg_advisory_xact_lock(42731)"))
            check(
                not db.scalar(select(User).filter_by(active=True, role="ADMIN")),
                "Admin already exists",
            )
        else:
            if actor is None:
                raise HTTPException(403, "Administrator required")
            require_admin(actor)
        role = data.role
    user = User(
        name=data.name,
        email=data.email.lower(),
        role=role,
        password_hash=hasher.hash(data.password),
    )
    return save(db, user, user if bootstrap else actor, "account created")


def change_user(db, actor, key, data=None, profile=False):
    if profile:
        if key != actor.id or isinstance(data, AdminEdit) or data is None:
            raise HTTPException(403, "Own profile only")
    else:
        require_admin(actor)
        db.execute(text("SELECT pg_advisory_xact_lock(42731)"))
        db.refresh(actor)
        require_admin(actor)
    user = get(db, User, key, True)
    if data:
        user.name = data.name
        user.email = data.email.lower()
        if isinstance(data, AdminEdit):
            user.role, user.active = data.role, data.active
    else:
        user.active = False
    db.flush()
    check(
        db.scalar(select(User).filter_by(active=True, role="ADMIN")) or profile,
        "Last active administrator",
    )
    return save(db, user, actor, "account updated" if data else "account deactivated")


def venue(db, actor, data=None, key=None):
    require_admin(actor)
    if key is None:
        if data is None:
            raise HTTPException(422, "Venue required")
        return save(db, Venue(**data.model_dump()), actor, "venue created")
    v = get(db, Venue, key, True)
    future = (
        select(Event)
        .filter_by(venue_id=key, status="SCHEDULED")
        .where(Event.ends_at > now())
    )
    if data:
        check(
            v.active and not db.scalar(future.where(Event.capacity > data.capacity)),
            "Invalid venue capacity or retired venue",
        )
        v.name, v.location, v.capacity = data.name, data.location, data.capacity
    else:
        check(not db.scalar(future), "Venue has bookings")
        v.active = False
    return save(db, v, actor, "venue updated" if data else "venue retired")


def available(db, v, start, end, exclude=None):
    if start >= end:
        raise HTTPException(422, "End must follow start")
    query = (
        select(Event.id)
        .filter_by(venue_id=v.id, status="SCHEDULED")
        .where(Event.starts_at < end, Event.ends_at > start)
    )
    if exclude:
        query = query.where(Event.id != exclude)
    return v.active and db.scalar(query) is None


def occupied(db, key):
    return db.scalar(
        select(func.count())
        .select_from(Registration)
        .filter_by(event_id=key, status="CONFIRMED")
    )


def detail(db, e, confirmed=None):
    local = e.starts_at.astimezone(ZoneInfo(e.timezone))
    status = "COMPLETED" if e.status == "SCHEDULED" and e.ends_at <= now() else e.status
    return EventOut(
        **{
            c.name: getattr(e, c.name)
            for c in Event.__table__.columns
            if c.name != "status"
        },
        date=local.date(),
        time=local.time(),
        status=status,
        remaining=0
        if status == "CANCELLED"
        else e.capacity - (occupied(db, e.id) if confirmed is None else confirmed),
    )


def schedule(db, actor, data, key=None):
    require_admin(actor)
    v = get(db, Venue, data.venue_id, True)
    e = get(db, Event, key, True) if key else Event(created_by=actor.id)
    if key:
        check(e.status == "SCHEDULED" and e.starts_at > now(), "Event closed")
        check(data.capacity >= occupied(db, key), "Capacity below occupancy")
    check(data.starts_at > now(), "Start must be in future")
    check(
        v.capacity >= data.capacity
        and available(db, v, data.starts_at, data.ends_at, key),
        "Venue unavailable or too small",
    )
    for name, value in data.model_dump(exclude={"date", "time"}).items():
        setattr(e, name, value)
    return detail(db, save(db, e, actor, "event updated" if key else "event created"))


def cancel_event(db, actor, key):
    require_admin(actor)
    e = get(db, Event, key, True)
    check(e.status == "SCHEDULED" and e.starts_at > now(), "Event closed")
    e.status = "CANCELLED"
    db.execute(
        update(Registration)
        .filter_by(event_id=key, status="CONFIRMED")
        .values(status="EVENT_CANCELLED")
    )
    return detail(db, save(db, e, actor, "event cancelled"))


def valid_booking(db, e):
    venue = get(db, Venue, e.venue_id)
    return (
        e.status == "SCHEDULED"
        and e.starts_at > now()
        and e.capacity <= venue.capacity
        and available(db, venue, e.starts_at, e.ends_at, exclude=e.id)
    )


def reserve(db, actor, key, cancel=False):
    e = get(db, Event, key, True)
    db.refresh(actor)
    if not actor.active:
        raise HTTPException(403, "Account disabled")
    check(e.status == "SCHEDULED" and e.starts_at > now(), "Event closed")
    r = db.scalar(
        select(Registration).filter_by(
            event_id=key, user_id=actor.id, status="CONFIRMED"
        )
    )
    if cancel:
        if not r:
            raise HTTPException(404, "No active registration")
        r.status = "CANCELLED"
    else:
        check(valid_booking(db, e), "Invalid venue booking")
        check(not r, "Already registered")
        check(occupied(db, key) < e.capacity, "No seats remaining")
        r = Registration(event_id=key, user_id=actor.id, registered_at=now())
    return save(db, r)


def search_events(db, q="", date=None, venue_id=None, status=None):
    confirmed = (
        select(func.count())
        .select_from(Registration)
        .where(Registration.event_id == Event.id, Registration.status == "CONFIRMED")
        .scalar_subquery()
    )
    query = select(Event, confirmed).order_by(Event.starts_at)
    if q:
        query = query.where(
            Event.title.icontains(q, autoescape=True)
            | Event.description.icontains(q, autoescape=True)
        )
    if venue_id:
        query = query.filter_by(venue_id=venue_id)
    if date:
        query = query.where(
            func.timezone(Event.timezone, Event.starts_at).cast(Date) == date
        )
    return [
        item
        for e, count in db.execute(query)
        if (item := detail(db, e, count)) and (not status or item.status == status)
    ]
