from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import User
from app.routers.params import RecordId
from app.schemas import BookingIn, BookingOut
from app.services import booking_service

router = APIRouter(prefix="/api", tags=["bookings"])


@router.post("/events/{event_id}/book", response_model=BookingOut, status_code=201)
def book(
    event_id: RecordId,
    body: BookingIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return booking_service.book_tickets(db, user, event_id, body.tickets)


@router.get("/bookings/me", response_model=list[BookingOut])
def my_bookings(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return booking_service.list_for_user(db, user)


@router.post("/bookings/{booking_id}/cancel", response_model=BookingOut)
def cancel(
    booking_id: RecordId,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return booking_service.cancel_booking(db, user, booking_id)
