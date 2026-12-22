import argparse
from datetime import timedelta
from getpass import getpass

from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import services as s
from app.core.config import zone
from app.db import engine
from app.models import Event, User, Venue
from app.schemas import AdminCreate, EventInput, VenueInput


def seed(db, actor, clock=s.now):
    current = clock().astimezone(zone)
    start = current.replace(hour=15, minute=0, second=0, microsecond=0) + timedelta(
        days=max(0, 5 - current.weekday())
    )
    if start <= current:
        start = current + timedelta(hours=2)
        start = start.replace(microsecond=0)
        if start.weekday() < 5:
            start = (start + timedelta(days=5 - start.weekday())).replace(
                hour=15, minute=0, second=0
            )
    v = db.scalar(select(Venue).filter_by(name="EventHub Demo Hall", active=True))
    if not v:
        v = s.venue(
            db,
            actor,
            VenueInput(name="EventHub Demo Hall", capacity=10, location="Campus"),
        )
    if not db.scalar(
        select(Event)
        .filter_by(venue_id=v.id, title="AI Workshop", status="SCHEDULED")
        .where(Event.starts_at > current)
    ):
        while not s.available(db, v, start, start + timedelta(hours=1)):
            start += timedelta(hours=1)
        s.schedule(
            db,
            actor,
            EventInput(
                title="AI Workshop",
                description="Introduction to machine learning",
                venue_id=v.id,
                date=start.date(),
                time=start.time(),
                starts_at=start,
                ends_at=start + timedelta(hours=1),
                capacity=1,
            ),
        )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["bootstrap", "seed"])
    args = parser.parse_args()
    try:
        with Session(engine) as db, db.begin():
            if args.action == "bootstrap":
                name = input("Admin name: ")
                email = input("Admin email: ")
                password = getpass("Password (10 to 128 characters): ")
                if password != getpass("Confirm password: "):
                    raise SystemExit("Passwords differ")
                s.create_user(
                    db,
                    AdminCreate(
                        name=name, email=email, password=password, role="ADMIN"
                    ),
                    bootstrap=True,
                )
            else:
                admin = db.scalar(
                    select(User).filter_by(active=True, role="ADMIN").order_by(User.id)
                )
                if not admin:
                    raise SystemExit("Bootstrap an administrator first")
                seed(db, admin)
    except HTTPException as exc:
        raise SystemExit(exc.detail) from None
    except ValidationError:
        raise SystemExit("Invalid account details") from None
    print("Complete")


if __name__ == "__main__":
    main()
