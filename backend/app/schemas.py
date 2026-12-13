"""Request and response bodies."""
from datetime import date, datetime, time
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    PlainSerializer,
    StringConstraints,
)

from app.clock import as_utc_naive
from app.models import BookingStatus, Category

Text = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
# Accepted with any offset, stored as naive UTC, returned with an explicit "Z".
UtcDateTime = Annotated[
    datetime,
    AfterValidator(as_utc_naive),
    PlainSerializer(lambda value: value.isoformat() + "Z", when_used="json"),
]


class Credentials(BaseModel):
    email: EmailStr
    # bcrypt only reads the first 72 bytes of a password.
    password: str = Field(min_length=8, max_length=72)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    is_admin: bool


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class EventIn(BaseModel):
    # Upper-cased so "rock-01" and "ROCK-01" count as the same code.
    event_code: Annotated[Text, AfterValidator(str.upper)]
    name: Text
    venue: Text
    category: Category
    date_time: UtcDateTime
    ticket_price: float = Field(ge=0, allow_inf_nan=False)
    seats_available: int = Field(ge=0, le=1_000_000)


class EventOut(EventIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class EventFilters(BaseModel):
    """Search query parameters; every filter is optional and they combine with AND."""

    name: str | None = None
    venue: str | None = None
    category: Category | None = None
    date_from: date | datetime | None = None
    date_to: date | datetime | None = None
    price_min: float | None = Field(default=None, ge=0)
    price_max: float | None = Field(default=None, ge=0)

    @property
    def starts_at_or_after(self) -> datetime | None:
        return self._boundary(self.date_from, time.min)

    @property
    def starts_at_or_before(self) -> datetime | None:
        # A bare date includes the whole of that day.
        return self._boundary(self.date_to, time.max)

    @staticmethod
    def _boundary(value: date | datetime | None, time_of_day: time) -> datetime | None:
        if value is None:
            return None
        if isinstance(value, datetime):
            return as_utc_naive(value)
        return datetime.combine(value, time_of_day)


class BookingIn(BaseModel):
    # strict: reject 1.5, "2" and true instead of silently converting them.
    tickets: int = Field(strict=True, ge=1)


class BookingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    event_id: int
    tickets: int
    total_price: float
    booked_at: UtcDateTime
    status: BookingStatus
    can_cancel: bool
    event: EventOut


class SeatsIn(BaseModel):
    seats: int = Field(strict=True, ge=1, le=1_000_000)
