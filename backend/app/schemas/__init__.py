from datetime import date as Date
from datetime import datetime
from datetime import time as Time
from typing import Annotated, Literal
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    model_validator,
)

from app.core.config import settings

Text = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=5000)
]
Capacity = Annotated[int, Field(strict=True, gt=0, le=2147483647)]
Role = Literal["ADMIN", "USER"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_max_length=5000)


class Login(Input):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)


class Signup(Login):
    name: Text


class AdminCreate(Signup):
    role: Role


class Profile(Input):
    name: Text
    email: EmailStr


class AdminEdit(Profile):
    active: bool = Field(strict=True)
    role: Role


class VenueInput(Input):
    name: Text
    location: Text
    capacity: Capacity


Category = Literal["Music", "Tech", "Workshops", "Design", "Sports", "Other"]


class EventInput(Input):
    category: Category = "Other"
    title: Text
    description: Text
    venue_id: UUID
    date: Date
    time: Time
    timezone: str = settings.event_timezone
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    capacity: Capacity

    @model_validator(mode="after")
    def validate_dates(self):
        try:
            start = self.starts_at.astimezone(ZoneInfo(self.timezone))
        except (ZoneInfoNotFoundError, OverflowError):
            raise ValueError("Invalid timezone or date")
        if (
            self.starts_at >= self.ends_at
            or start.date() != self.date
            or start.time() != self.time
            or self.time.tzinfo
        ):
            raise ValueError("Inconsistent event times")
        return self


class UserOut(Profile):
    model_config = ConfigDict(from_attributes=True)
    # Stored addresses (e.g. the seeded catalog user) are not re-validated on output.
    email: str  # type: ignore[assignment]
    id: UUID
    role: Role
    active: bool


class VenueOut(VenueInput):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    active: bool


class RegistrationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user_id: UUID
    event_id: UUID
    registered_at: datetime
    status: str


class EventOut(EventInput):
    id: UUID
    created_by: UUID
    status: str
    remaining: int


class Token(BaseModel):
    access_token: str
    expires_at: datetime
