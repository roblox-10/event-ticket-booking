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
