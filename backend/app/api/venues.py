from uuid import UUID

from fastapi import APIRouter
from pydantic import AwareDatetime
from sqlalchemy import select

from app import services as s
from app.core.security import DB, Actor
from app.models import Venue
from app.schemas import VenueInput, VenueOut

router = APIRouter()


@router.get("/venues", response_model=list[VenueOut])
def venues(db: DB, actor: Actor):
    return db.scalars(select(Venue).order_by(Venue.name)).all()


@router.post("/venues", response_model=VenueOut)
def create(data: VenueInput, db: DB, actor: Actor):
    return s.venue(db, actor, data)


@router.get("/venues/{id}", response_model=VenueOut)
def venue(id: UUID, db: DB, actor: Actor):
    return s.get(db, Venue, id)


@router.put("/venues/{id}", response_model=VenueOut)
def edit(id: UUID, data: VenueInput, db: DB, actor: Actor):
    return s.venue(db, actor, data, id)


@router.delete("/venues/{id}", response_model=VenueOut)
def retire(id: UUID, db: DB, actor: Actor):
    return s.venue(db, actor, key=id)


@router.get("/venues/{id}/availability")
def availability(
    id: UUID, starts_at: AwareDatetime, ends_at: AwareDatetime, db: DB, actor: Actor
) -> dict[str, bool]:
    return {"available": s.available(db, s.get(db, Venue, id), starts_at, ends_at)}
