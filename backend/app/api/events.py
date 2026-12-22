from datetime import date as Day
from typing import Literal
from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import func, select

from app import services as s
from app.core.security import DB, Actor
from app.models import Event, Registration
from app.schemas import EventInput, EventOut

router = APIRouter()


@router.get("/events", response_model=list[EventOut])
def search(
    db: DB,
    actor: Actor,
    q: str = "",
    date: Day | None = None,
    venue_id: UUID | None = None,
    status: Literal["CANCELLED", "SCHEDULED", "COMPLETED"] | None = None,
):
    return s.search_events(db, q, date, venue_id, status)


@router.post("/events", response_model=EventOut)
def create(data: EventInput, db: DB, actor: Actor):
    return s.schedule(db, actor, data)


@router.get("/events/{id}", response_model=EventOut)
def event(id: UUID, db: DB, actor: Actor):
    return s.detail(db, s.get(db, Event, id))


@router.put("/events/{id}", response_model=EventOut)
def edit(id: UUID, data: EventInput, db: DB, actor: Actor):
    return s.schedule(db, actor, data, id)


@router.delete("/events/{id}", response_model=EventOut)
def cancel(id: UUID, db: DB, actor: Actor):
    return s.cancel_event(db, actor, id)


@router.get("/stats")
def stats(db: DB, actor: Actor) -> dict[str, int]:
    registrations = (
        select(func.count()).select_from(Registration).filter_by(status="CONFIRMED")
    )
    if actor.role != "ADMIN":
        registrations = registrations.where(Registration.user_id == actor.id)
    events = (
        select(func.count())
        .select_from(Event)
        .where(Event.status == "SCHEDULED", Event.starts_at > s.now())
    )
    return {
        "events": db.scalar(events) or 0,
        "registrations": db.scalar(registrations) or 0,
    }
