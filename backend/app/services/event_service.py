"""Event management rules."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clock import utc_now
from app.errors import Conflict, DomainError, NotFound
from app.models import Booking, Event
from app.schemas import EventFilters, EventIn


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFound("Event not found")
    return event


def list_upcoming(db: Session) -> list[Event]:
    query = select(Event).where(Event.date_time > utc_now()).order_by(Event.date_time)
    return list(db.scalars(query))


def search_events(db: Session, filters: EventFilters) -> list[Event]:
    candidates = (
        (filters.name, lambda v: Event.name.icontains(v, autoescape=True)),
        (filters.venue, lambda v: Event.venue.icontains(v, autoescape=True)),
        (filters.category, lambda v: Event.category == v),
        (filters.starts_at_or_after, lambda v: Event.date_time >= v),
        (filters.starts_at_or_before, lambda v: Event.date_time <= v),
        (filters.price_min, lambda v: Event.ticket_price >= v),
        (filters.price_max, lambda v: Event.ticket_price <= v),
    )
    conditions = [build(value) for value, build in candidates if value not in (None, "")]
    return list(db.scalars(select(Event).where(*conditions).order_by(Event.date_time)))


def create_event(db: Session, data: EventIn) -> Event:
    event = Event(**data.model_dump())
    db.add(event)
    _commit_unique_code(db, data.event_code)
    return event


def update_event(db: Session, event_id: int, data: EventIn) -> Event:
    event = get_event(db, event_id)
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    _commit_unique_code(db, data.event_code)
    return event


def add_seats(db: Session, event_id: int, seats: int) -> Event:
    event = get_event(db, event_id)
    # Increment in SQL so a booking made at the same moment is not overwritten.
    event.seats_available = Event.seats_available + seats
    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = get_event(db, event_id)
    if db.scalar(select(Booking.id).where(Booking.event_id == event_id).limit(1)):
        raise Conflict("This event has bookings, so it cannot be deleted")
    db.delete(event)
    db.commit()


def _commit_unique_code(db: Session, event_code: str) -> None:
    """Let the database enforce uniqueness, so concurrent requests cannot slip through."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DomainError(f"Event code '{event_code}' already exists")
