"""Request and response bodies."""
from datetime import date, datetime, time
from typing import Annotated

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    EmailStr,
    Field,
    PlainSerializer,
    StringConstraints,
    field_validator,
    model_validator,
)

from app.clock import as_utc_naive
from app.models import BookingStatus, Category

MAX_PASSWORD_BYTES = 72
MAX_PRICE = 10_000_000
MAX_COUNT = 1_000_000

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
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def fits_in_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > MAX_PASSWORD_BYTES:
            raise ValueError(f"Password must be at most {MAX_PASSWORD_BYTES} bytes")
        return value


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
    ticket_price: float = Field(ge=0, le=MAX_PRICE, allow_inf_nan=False)
    seats_available: int = Field(ge=0, le=MAX_COUNT)

    @field_validator("ticket_price")
    @classmethod
    def whole_paise(cls, value: float) -> float:
        if round(value, 2) != value:
            raise ValueError("Price can have at most two decimal places")
        return value


class EventOut(EventIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


def _parse_date_or_datetime(value: object) -> object:
    """Decide by shape, so a midnight timestamp is not mistaken for a bare date."""
    if not isinstance(value, str):
        return value
    parser = date if len(value) == len("YYYY-MM-DD") else datetime
    return parser.fromisoformat(value)


DateOrDateTime = Annotated[date | datetime, BeforeValidator(_parse_date_or_datetime)]


class EventFilters(BaseModel):
    """Search query parameters; every filter is optional and they combine with AND."""

    name: str | None = None
    venue: str | None = None
    category: Category | None = None
    date_from: DateOrDateTime | None = None
    date_to: DateOrDateTime | None = None
    price_min: float | None = Field(default=None, ge=0)
    price_max: float | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def ranges_are_ordered(self):
        low, high = self.price_min, self.price_max
        if low is not None and high is not None and low > high:
            raise ValueError("price_min must not be after price_max")
        start, end = self.starts_at_or_after, self.starts_at_or_before
        if start and end and start > end:
            raise ValueError("date_from must not be after date_to")
        return self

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
    tickets: int = Field(strict=True, ge=1, le=MAX_COUNT)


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
    seats: int = Field(strict=True, ge=1, le=MAX_COUNT)
