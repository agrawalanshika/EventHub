import uuid
from datetime import datetime
from typing import ClassVar

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    type_annotation_map: ClassVar[dict] = {datetime: DateTime(timezone=True)}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)


class User(Base):
    __tablename__ = "users"
    name: Mapped[str]
    email: Mapped[str]
    password_hash: Mapped[str]
    role: Mapped[str] = mapped_column(default="USER")
    active: Mapped[bool] = mapped_column(default=True)


class Venue(Base):
    __tablename__ = "venues"
    name: Mapped[str]
    location: Mapped[str]
    capacity: Mapped[int]
    active: Mapped[bool] = mapped_column(default=True)


class Event(Base):
    __tablename__ = "events"
    title: Mapped[str]
    category: Mapped[str] = mapped_column(default="Other")
    description: Mapped[str]
    venue_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("venues.id"))
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    capacity: Mapped[int]
    starts_at: Mapped[datetime]
    ends_at: Mapped[datetime]
    timezone: Mapped[str]
    status: Mapped[str] = mapped_column(default="SCHEDULED")


class Registration(Base):
    __tablename__ = "registrations"
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    event_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("events.id"))
    registered_at: Mapped[datetime]
    status: Mapped[str] = mapped_column(default="CONFIRMED")


class Audit(Base):
    __tablename__ = "audit_logs"
    actor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    action: Mapped[str]
    target_id: Mapped[uuid.UUID]
    timestamp: Mapped[datetime]
    summary: Mapped[str]
