import re
from datetime import datetime
from uuid import UUID
from zoneinfo import ZoneInfo

from pydantic import Field

from app import services as s
from app.agent.state import Result
from app.core.security import require_admin
from app.models import Event
from app.schemas import EventInput, Input
from app.tools.event_tools import Clarify, describe


class Edit(Input):
    event_id: UUID | None = None
    changes: dict = Field(default_factory=dict)


def manage(db, actor, plan, message, context):
    require_admin(actor)
    update = plan.tool == "update_event"
    confirmation = "confirm update" if update else "confirm event cancellation"
    if message.lower() == confirmation:
        draft = context.pop("change", None)
        if not draft or draft["tool"] != plan.tool:
            raise Clarify("No matching change is awaiting confirmation.")
        key = UUID(draft["id"])
        current = s.get(db, Event, key, True)
        s.check(
            snapshot(db, current) == draft["original"],
            "Event changed. Review it again.",
        )
        event = (
            s.schedule(db, actor, EventInput.model_validate(draft["data"]), key)
            if update
            else s.cancel_event(db, actor, key)
        )
        return Result(
            events=[event],
            text=("Updated " if update else "Cancelled ") + describe(event),
        )

    if not re.match(
        r"^(?:please )?(?:update|edit|change)\b"
        if update
        else r"^(?:please )?cancel (?:the )?event\b",
        message,
        re.IGNORECASE,
    ):
        raise Clarify("Explicitly request the event change first.")
    args = Edit.model_validate(plan.arguments)
    ids = context.get("ids", [])
    key = args.event_id or (UUID(ids[0]) if len(ids) == 1 else None)
    if not key or (str(key) not in message.lower() and str(key) not in ids):
        raise Clarify("Which event? Give its ID.")
    current = s.get(db, Event, key)
    original = snapshot(db, current)
    data = dict(original)
    if update:
        if not args.changes:
            raise Clarify("What should change?")
        data.update(args.changes)
        if {"starts_at", "timezone"} & args.changes.keys():
            try:
                local = datetime.fromisoformat(str(data["starts_at"])).astimezone(
                    ZoneInfo(data["timezone"])
                )
            except (TypeError, ValueError, KeyError, OverflowError):
                raise Clarify("Check the start time and timezone.") from None
            data.update(date=local.date(), time=local.time())
        data = EventInput.model_validate(data).model_dump(mode="json")
    context["change"] = {
        "tool": plan.tool,
        "id": str(key),
        "original": original,
        "data": data,
    }
    summary = (
        ", ".join(f"{k}={v}" for k, v in data.items() if v != original[k])
        if update
        else "cancel the event and all confirmed registrations"
    )
    if not summary:
        raise Clarify("No changes specified.")
    raise Clarify(
        f"{current.title} ({key}): {summary}. Reply '{confirmation}' to proceed."
    )


def snapshot(db, event):
    return s.detail(db, event).model_dump(
        mode="json", include=set(EventInput.model_fields)
    )
