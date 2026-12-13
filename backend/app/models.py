"""Database tables. Datetimes are stored as naive UTC."""
from datetime import datetime
from enum import StrEnum

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.clock import has_started

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    hashed_password: Mapped[str]
    is_admin: Mapped[bool] = mapped_column(default=False)


class Category(StrEnum):
    CONCERT = "concert"
    CONFERENCE = "conference"
    SPORTS = "sports"
    THEATRE = "theatre"


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_code: Mapped[str] = mapped_column(unique=True, index=True)
    name: Mapped[str]
    venue: Mapped[str]
    category: Mapped[str]
    date_time: Mapped[datetime]
    ticket_price: Mapped[float]
    seats_available: Mapped[int]


class BookingStatus(StrEnum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    event_id: Mapped[int] = mapped_column(ForeignKey("events.id"), index=True)
    tickets: Mapped[int]
    total_price: Mapped[float]
    booked_at: Mapped[datetime]
    status: Mapped[str] = mapped_column(default=BookingStatus.CONFIRMED)

    event: Mapped[Event] = relationship(lazy="joined")

    @property
    def can_cancel(self) -> bool:
        return self.status == BookingStatus.CONFIRMED and not has_started(self.event.date_time)
