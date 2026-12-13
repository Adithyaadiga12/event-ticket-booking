"""Event management rules."""
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.clock import utc_now
from app.errors import DomainError, NotFound
from app.models import Event
from app.schemas import EventIn


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise NotFound("Event not found")
    return event


def list_upcoming(db: Session) -> list[Event]:
    query = select(Event).where(Event.date_time > utc_now()).order_by(Event.date_time)
    return list(db.scalars(query))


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


def delete_event(db: Session, event_id: int) -> None:
    db.delete(get_event(db, event_id))
    db.commit()


def _commit_unique_code(db: Session, event_code: str) -> None:
    """Let the database enforce uniqueness, so concurrent requests cannot slip through."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise DomainError(f"Event code '{event_code}' already exists")
