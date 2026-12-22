from typing import Literal
from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import select

from app import services as s
from app.core.security import DB, Actor, require_admin
from app.models import Event, Registration
from app.schemas import RegistrationOut

router = APIRouter()


@router.post("/events/{id}/register", response_model=RegistrationOut)
def register(id: UUID, db: DB, actor: Actor):
    return s.reserve(db, actor, id)


@router.delete("/events/{id}/register", response_model=RegistrationOut)
def cancel(id: UUID, db: DB, actor: Actor):
    return s.reserve(db, actor, id, True)


@router.get("/events/{id}/registrations", response_model=list[RegistrationOut])
def roster(id: UUID, db: DB, actor: Actor):
    require_admin(actor)
    s.get(db, Event, id)
    return db.scalars(
        select(Registration).filter_by(event_id=id).order_by(Registration.registered_at)
    ).all()


@router.get("/registrations/me", response_model=list[RegistrationOut])
def mine(
    db: DB,
    actor: Actor,
    event_id: UUID | None = None,
    status: Literal["CONFIRMED", "CANCELLED", "EVENT_CANCELLED"] | None = None,
):
    query = (
        select(Registration)
        .filter_by(user_id=actor.id)
        .order_by(Registration.registered_at.desc())
    )
    if event_id:
        query = query.filter_by(event_id=event_id)
    if status:
        query = query.filter_by(status=status)
    return db.scalars(query).all()
