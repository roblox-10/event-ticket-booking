from datetime import datetime
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import admin_user, current_user
from app.models import Booking, Event, User
from app.schemas import BookingIn, BookingOut, EventIn, EventOut, SeatsIn
from app.services import book_tickets
from app.time import to_naive_utc, utc_now

# Every event route requires a logged-in user.
router = APIRouter(
    prefix="/api/events", tags=["events"], dependencies=[Depends(current_user)]
)


def get_event_or_404(event_id: int, db: Session = Depends(get_db)) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(404, "Event not found")
    return event


def ensure_code_is_free(db: Session, code: str, own_id: Optional[int] = None) -> None:
    existing = db.scalar(select(Event).where(Event.code == code))
    if existing and existing.id != own_id:
        raise HTTPException(409, "Event code already exists")


@router.post(
    "", response_model=EventOut, status_code=201, dependencies=[Depends(admin_user)]
)
def add_event(data: EventIn, db: Session = Depends(get_db)):
    ensure_code_is_free(db, data.code)
    event = Event(**data.model_dump())
    db.add(event)
    db.commit()
    return event


def upcoming_events():
    return select(Event).where(Event.starts_at > utc_now()).order_by(Event.starts_at)


@router.get("", response_model=list[EventOut])
def list_events(db: Session = Depends(get_db)):
    return db.scalars(upcoming_events()).all()


@router.get("/search", response_model=list[EventOut])
def search_events(
    name: Optional[str] = None,
    venue: Optional[str] = None,
    category: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    min_price: Optional[Decimal] = None,
    max_price: Optional[Decimal] = None,
    db: Session = Depends(get_db),
):
    """Filter upcoming events. All filters are optional and combine with AND."""
    query = upcoming_events()
    if name:
        query = query.where(func.lower(Event.name).contains(name.lower(), autoescape=True))
    if venue:
        query = query.where(func.lower(Event.venue).contains(venue.lower(), autoescape=True))
    if category:
        query = query.where(Event.category == category.lower())
    if date_from:
        query = query.where(Event.starts_at >= to_naive_utc(date_from))
    if date_to:
        query = query.where(Event.starts_at <= to_naive_utc(date_to))
    if min_price is not None:
        query = query.where(Event.price >= min_price)
    if max_price is not None:
        query = query.where(Event.price <= max_price)
    return db.scalars(query).all()


@router.put(
    "/{event_id}", response_model=EventOut, dependencies=[Depends(admin_user)]
)
def update_event(
    data: EventIn,
    event: Event = Depends(get_event_or_404),
    db: Session = Depends(get_db),
):
    ensure_code_is_free(db, data.code, own_id=event.id)
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    db.commit()
    return event


@router.delete("/{event_id}", status_code=204, dependencies=[Depends(admin_user)])
def delete_event(
    event: Event = Depends(get_event_or_404), db: Session = Depends(get_db)
):
    # Booking records must survive, so a booked event stays.
    if db.scalar(select(Booking.id).where(Booking.event_id == event.id).limit(1)):
        raise HTTPException(409, "Event has bookings and cannot be deleted")
    db.delete(event)
    db.commit()


@router.post("/{event_id}/book", response_model=BookingOut, status_code=201)
def book_event(
    data: BookingIn,
    event: Event = Depends(get_event_or_404),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    return book_tickets(db, user, event, data.tickets)


@router.post(
    "/{event_id}/add-seats",
    response_model=EventOut,
    dependencies=[Depends(admin_user)],
)
def add_seats(
    data: SeatsIn,
    event: Event = Depends(get_event_or_404),
    db: Session = Depends(get_db),
):
    event.seats_available = Event.seats_available + data.seats
    db.commit()
    return event
