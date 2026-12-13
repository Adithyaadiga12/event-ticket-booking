from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, require_admin
from app.routers.params import RecordId
from app.schemas import EventFilters, EventIn, EventOut, SeatsIn
from app.services import event_service

router = APIRouter(
    prefix="/api/events", tags=["events"], dependencies=[Depends(get_current_user)]
)
admin_only = [Depends(require_admin)]


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    return event_service.list_upcoming(db)


@router.get("/search", response_model=list[EventOut])
def search_events(filters: Annotated[EventFilters, Query()], db: Session = Depends(get_db)):
    return event_service.search_events(db, filters)


@router.post("", response_model=EventOut, status_code=201, dependencies=admin_only)
def create_event(body: EventIn, db: Session = Depends(get_db)):
    return event_service.create_event(db, body)


@router.put("/{event_id}", response_model=EventOut, dependencies=admin_only)
def update_event(event_id: RecordId, body: EventIn, db: Session = Depends(get_db)):
    return event_service.update_event(db, event_id, body)


@router.delete("/{event_id}", status_code=204, dependencies=admin_only)
def delete_event(event_id: RecordId, db: Session = Depends(get_db)):
    event_service.delete_event(db, event_id)


@router.post("/{event_id}/add-seats", response_model=EventOut, dependencies=admin_only)
def add_seats(event_id: RecordId, body: SeatsIn, db: Session = Depends(get_db)):
    return event_service.add_seats(db, event_id, body.seats)
