from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import select, text

from app import services as s
from app.core.security import DB, Actor, require_admin
from app.models import Event, Venue
from app.observability import metrics

router = APIRouter()


@router.get("/discover")
def discover(db: DB):
    names = dict(db.execute(select(Venue.id, Venue.name)).all())
    return [
        {
            **e.model_dump(exclude={"created_by", "description"}),
            "venue_name": names[e.venue_id],
        }
        for e in s.search_events(db, status="SCHEDULED")
        if e.starts_at > s.now()
    ]


@router.get("/bookmarks")
def bookmarks(actor: Actor, db: DB):
    return db.scalars(
        text("SELECT event_id FROM bookmarks WHERE user_id=:uid"), {"uid": actor.id}
    ).all()


@router.put("/bookmarks/{id}")
def bookmark(id: UUID, actor: Actor, db: DB):
    s.get(db, Event, id)
    db.execute(
        text("INSERT INTO bookmarks VALUES (:uid,:eid) ON CONFLICT DO NOTHING"),
        {"uid": actor.id, "eid": id},
    )
    return {"saved": True}


@router.delete("/bookmarks/{id}")
def unbookmark(id: UUID, actor: Actor, db: DB):
    db.execute(
        text("DELETE FROM bookmarks WHERE user_id=:uid AND event_id=:eid"),
        {"uid": actor.id, "eid": id},
    )
    return {"saved": False}


@router.get("/metrics")
def timings(db: DB, actor: Actor):
    require_admin(actor)
    return metrics()
