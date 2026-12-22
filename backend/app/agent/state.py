from typing import Literal, TypedDict
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas import EventOut, Input, Text


class Question(Input):
    message: Text
    session_id: UUID | None = None


class Citation(BaseModel):
    filename: str
    page: int = Field(ge=1)


class Answer(BaseModel):
    session_id: UUID
    run_id: UUID
    request_id: UUID
    final_response: str
    citations: list[Citation] = Field(default_factory=list)


class Plan(BaseModel):
    model_config = ConfigDict(extra="forbid")
    tool: Literal[
        "search_events",
        "search_event_policy",
        "create_event",
        "get_event_details",
        "clarify",
        "update_event",
        "cancel_event",
        "register_participant",
        "cancel_registration",
        "check_venue_availability",
        "search_venues",
        "my_registrations",
    ]
    arguments: dict = Field(default_factory=dict)


class Result(BaseModel):
    citations: list[dict] = Field(default_factory=list)
    condition: Literal["allowed", "disallowed", "unknown"] | None = None
    available: bool | None = None
    registration_id: UUID | None = None
    events: list[EventOut]
    text: str


class AgentState(TypedDict):
    user_id: UUID
    message: str
    intent: str
    tool_calls: list[Plan]
    tool_results: list[Result]
    retrieved_documents: list[dict]
    final_response: str
    repeat: bool
