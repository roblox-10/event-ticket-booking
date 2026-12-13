from datetime import datetime, timedelta, timezone

import pytest

from tests.conftest import event_data, login_headers


def yesterday():
    return (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()


def book(client, headers, event, tickets):
    return client.post(
        f"/api/events/{event['id']}/book", json={"tickets": tickets}, headers=headers
    )


def seats_left(client, headers, event):
    events = client.get("/api/events", headers=headers).json()
    return next(e["seats_available"] for e in events if e["id"] == event["id"])


def test_booking_is_recorded_and_reduces_seats(client, user_headers, create_event):
    event = create_event(seats_available=10, price=99.99)

    response = book(client, user_headers, event, 3)

    assert response.status_code == 201
    booking = response.json()
    assert booking["tickets"] == 3
    assert booking["total_price"] == 299.97
    assert booking["status"] == "confirmed"
    assert booking["booked_at"].endswith("Z")
    assert booking["event"]["id"] == event["id"]
    assert booking["user_id"] > 0
    assert seats_left(client, user_headers, event) == 7


@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", True])
def test_ticket_count_must_be_a_positive_whole_number(
    client, user_headers, create_event, tickets
):
    event = create_event(seats_available=10)

    assert book(client, user_headers, event, tickets).status_code == 422
    assert seats_left(client, user_headers, event) == 10


def test_cannot_book_more_than_the_seats_available(client, user_headers, create_event):
    event = create_event(seats_available=2)

    response = book(client, user_headers, event, 3)

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough seats available"
    assert seats_left(client, user_headers, event) == 2


def test_cannot_book_a_past_event(client, user_headers, create_event):
    event = create_event(starts_at=yesterday())

    response = book(client, user_headers, event, 1)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"


def test_cannot_book_an_unknown_event(client, user_headers):
    assert book(client, user_headers, {"id": 999}, 1).status_code == 404


@pytest.fixture
def other_headers(client):
    body = {"email": "other@example.com", "password": "Secret123!"}
    client.post("/api/auth/register", json=body)
    return login_headers(client, body["email"])


def cancel(client, headers, booking):
    return client.post(f"/api/bookings/{booking['id']}/cancel", headers=headers)


def test_users_see_only_their_own_bookings(
    client, user_headers, other_headers, create_event
):
    event = create_event()
    mine = book(client, user_headers, event, 1).json()
    book(client, other_headers, event, 2)

    response = client.get("/api/bookings/me", headers=user_headers)

    assert [b["id"] for b in response.json()] == [mine["id"]]


def test_cancelling_returns_the_seats(client, user_headers, create_event):
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event, 4).json()

    response = cancel(client, user_headers, booking)

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert seats_left(client, user_headers, event) == 10


def test_a_booking_cannot_be_cancelled_twice(client, user_headers, create_event):
    event = create_event(seats_available=10)
    booking = book(client, user_headers, event, 4).json()
    cancel(client, user_headers, booking)

    response = cancel(client, user_headers, booking)

    assert response.status_code == 409
    assert seats_left(client, user_headers, event) == 10


def test_only_the_owner_can_cancel(
    client, user_headers, other_headers, admin_headers, create_event
):
    booking = book(client, user_headers, create_event(), 1).json()

    assert cancel(client, other_headers, booking).status_code == 403
    assert cancel(client, admin_headers, booking).status_code == 403


def test_cannot_cancel_after_the_event_starts(
    client, user_headers, admin_headers, create_event
):
    event = create_event()
    booking = book(client, user_headers, event, 1).json()
    started = event_data(starts_at=yesterday())
    client.put(f"/api/events/{event['id']}", json=started, headers=admin_headers)

    response = cancel(client, user_headers, booking)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has already started"


def test_cancelling_an_unknown_booking_is_not_found(client, user_headers):
    assert cancel(client, user_headers, {"id": 999}).status_code == 404
