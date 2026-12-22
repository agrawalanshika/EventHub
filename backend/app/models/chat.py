from datetime import datetime
from uuid import UUID

from sqlalchemy import ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models import Base


class Thread(Base):
    __tablename__ = "agent_sessions"
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime]
    context: Mapped[dict] = mapped_column(JSONB, default=dict)
    title: Mapped[str | None]
    deleted_at: Mapped[datetime | None]


class Run(Base):
    __tablename__ = "agent_runs"
    session_id: Mapped[UUID] = mapped_column(ForeignKey("agent_sessions.id"))
    started_at: Mapped[datetime]
    request_id: Mapped[UUID]
    message: Mapped[str]
    intent: Mapped[str] = mapped_column(default="unknown")
    status: Mapped[str] = mapped_column(default="running")
    final_response: Mapped[str] = mapped_column(default="")
    citations: Mapped[list[dict]] = mapped_column(JSONB, default=list)
    latency_ms: Mapped[int] = mapped_column(default=0)
    error: Mapped[str | None]


class Call(Base):
    __tablename__ = "tool_calls"
    run_id: Mapped[UUID] = mapped_column(ForeignKey("agent_runs.id"))
    position: Mapped[int]
    tool: Mapped[str]
    input: Mapped[dict] = mapped_column(JSONB)
    output: Mapped[dict] = mapped_column(JSONB, default=dict)
    error: Mapped[str | None]
    latency_ms: Mapped[int] = mapped_column(default=0)
