"""Booking rules."""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.clock import has_started, utc_now
from app.errors import DomainError
from app.models import Booking, Event, User
from app.services.event_service import get_event


def book_tickets(db: Session, user: User, event_id: int, tickets: int) -> Booking:
    event = get_event(db, event_id)
    if has_started(event.date_time):
        raise DomainError("This event has already started and can no longer be booked")

    _reserve_seats(db, event, tickets)
    booking = Booking(
        user_id=user.id,
        event=event,
        tickets=tickets,
        total_price=round(event.ticket_price * tickets, 2),
        booked_at=utc_now(),
    )
    db.add(booking)
    db.commit()
    return booking


def list_for_user(db: Session, user: User) -> list[Booking]:
    query = select(Booking).where(Booking.user_id == user.id).order_by(Booking.id.desc())
    return list(db.scalars(query))


def _reserve_seats(db: Session, event: Event, tickets: int) -> None:
    """Check and decrement in one statement, so two buyers cannot oversell."""
    result = db.execute(
        update(Event)
        .where(Event.id == event.id, Event.seats_available >= tickets)
        .values(seats_available=Event.seats_available - tickets)
    )
    if result.rowcount == 0:
        db.rollback()
        raise DomainError(f"Only {event.seats_available} seats are available")
    db.refresh(event)
