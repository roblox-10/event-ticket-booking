"""Booking business rules, kept apart from the HTTP layer."""
from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models import Booking, Event, User
from app.time import utc_now


class BookingError(Exception):
    """A request that breaks a business rule."""


def book_tickets(db: Session, user: User, event: Event, tickets: int) -> Booking:
    if event.starts_at <= utc_now():
        raise BookingError("Event has already started")

    # Check and subtract in one statement so two buyers cannot oversell.
    result = db.execute(
        update(Event)
        .where(Event.id == event.id, Event.seats_available >= tickets)
        .values(seats_available=Event.seats_available - tickets)
    )
    if result.rowcount == 0:
        raise BookingError("Not enough seats available")

    booking = Booking(
        user_id=user.id,
        event=event,
        tickets=tickets,
        total_price=event.price * tickets,
    )
    db.add(booking)
    db.commit()
    return booking


def cancel_booking(db: Session, booking: Booking) -> Booking:
    if booking.event.starts_at <= utc_now():
        raise BookingError("Event has already started")

    # Only a confirmed booking changes, so seats are returned at most once.
    result = db.execute(
        update(Booking)
        .where(Booking.id == booking.id, Booking.status == "confirmed")
        .values(status="cancelled")
    )
    if result.rowcount == 0:
        raise BookingError("Booking is already cancelled")

    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
    )
    db.commit()
    return booking


def cancel_booking(db: Session, booking: Booking) -> Booking:
    if booking.event.starts_at <= utc_now():
        raise BookingError("Event has already started")

    # Only a confirmed booking changes, so seats are returned at most once.
    result = db.execute(
        update(Booking)
        .where(Booking.id == booking.id, Booking.status == "confirmed")
        .values(status="cancelled")
    )
    if result.rowcount == 0:
        raise BookingError("Booking is already cancelled")

    db.execute(
        update(Event)
        .where(Event.id == booking.event_id)
        .values(seats_available=Event.seats_available + booking.tickets)
    )
    db.commit()
    return booking
