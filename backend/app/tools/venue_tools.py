from uuid import UUID

from pydantic import AwareDatetime

from app import services as s
from app.agent.state import Result
from app.models import Event, Venue
from app.schemas import Input


class Slot(Input):
    venue_id: UUID
    starts_at: AwareDatetime
    ends_at: AwareDatetime


class Booking(Input):
    event_id: UUID


def check_venue_availability(db, args):
    if "event_id" not in args:
        slot = Slot.model_validate(args)
        venue = s.get(db, Venue, slot.venue_id)
        free = s.available(db, venue, slot.starts_at, slot.ends_at)
        return Result(
            events=[],
            available=free,
            text=f"{venue.name} is {'available' if free else 'unavailable'} for that time.",
        )
    booking = Booking.model_validate(args)
    e = s.get(db, Event, booking.event_id)
    event = s.detail(db, e)
    valid = s.valid_booking(db, e)
    open_for_signup = valid and event.remaining > 0
    reason = (
        "Booking unavailable"
        if not valid
        else f"{event.remaining} seat{'s' if event.remaining != 1 else ''} left"
        if event.remaining
        else "Sold out"
    )
    return Result(
        events=[event], text=f"{event.title}: {reason}.", available=open_for_signup
    )
