"""Request and response bodies."""
from datetime import datetime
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
from app.models import Category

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
