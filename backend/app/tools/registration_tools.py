from app import services as s
from app.agent.state import Result
from app.models import Event
from app.tools.venue_tools import Booking


def change_registration(db, actor, args, cancel):
    key = Booking.model_validate(args).event_id
    registration = s.reserve(db, actor, key, cancel=cancel)
    event = s.detail(db, s.get(db, Event, key))
    action = "Cancelled registration for" if cancel else "Registered for"
    return Result(
        events=[event],
        registration_id=registration.id,
        text=f"{action} {event.title} on {event.date} at {event.time} {event.timezone}. Registration ID: {registration.id}.",
    )
