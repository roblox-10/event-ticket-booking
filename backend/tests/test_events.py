from datetime import datetime, timedelta, timezone

import pytest

from tests.conftest import event_data


def test_admin_can_add_an_event(client, admin_headers):
    response = client.post("/api/events", json=event_data(), headers=admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert (body["code"], body["price"], body["seats_available"]) == ("ROCK1", 499.5, 100)
    assert body["starts_at"].endswith("Z")


def test_only_admins_can_add_events(client, user_headers):
    assert client.post("/api/events", json=event_data()).status_code == 401
    response = client.post("/api/events", json=event_data(), headers=user_headers)
    assert response.status_code == 403


def test_duplicate_event_code_is_rejected(client, admin_headers, create_event):
    create_event()

    response = client.post(
        "/api/events", json=event_data(code="rock1"), headers=admin_headers
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Event code already exists"


@pytest.mark.parametrize(
    "field, value",
    [("name", "  "), ("price", -1), ("seats_available", -5), ("seats_available", 1.5)],
)
def test_invalid_event_details_are_rejected(client, admin_headers, field, value):
    body = event_data(**{field: value})
    response = client.post("/api/events", json=body, headers=admin_headers)

    assert response.status_code == 422


def days_from_now(days):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()


def codes(response):
    assert response.status_code == 200, response.text
    return [event["code"] for event in response.json()]


def test_list_shows_only_upcoming_events_soonest_first(client, user_headers, create_event):
    create_event(code="LATER", starts_at=days_from_now(20))
    create_event(code="SOON", starts_at=days_from_now(2))
    create_event(code="OLD", starts_at=days_from_now(-2))

    assert codes(client.get("/api/events", headers=user_headers)) == ["SOON", "LATER"]


def test_listing_requires_login(client):
    assert client.get("/api/events").status_code == 401


@pytest.mark.parametrize(
    "params, expected",
    [
        ({"name": "rock"}, ["ROCK1"]),
        ({"venue": "hall"}, ["TECH1"]),
        ({"category": "Conference"}, ["TECH1"]),
        ({"min_price": 1000}, ["TECH1"]),
        ({"max_price": 499.5}, ["ROCK1"]),
        ({"name": "%"}, []),
    ],
)
def test_search_filters_events(client, user_headers, create_event, params, expected):
    create_event()
    create_event(
        code="TECH1", name="Dev Summit", venue="Expo Hall",
        category="conference", price=1500,
    )

    response = client.get("/api/events/search", params=params, headers=user_headers)

    assert codes(response) == expected


def test_search_by_date_range(client, user_headers, create_event):
    create_event(code="SOON", starts_at=days_from_now(2))
    create_event(code="LATER", starts_at=days_from_now(20))
    params = {"date_from": days_from_now(10), "date_to": days_from_now(30)}

    response = client.get("/api/events/search", params=params, headers=user_headers)

    assert codes(response) == ["LATER"]


def test_admin_can_update_an_event(client, admin_headers, create_event):
    event = create_event()
    changed = event_data(name="Jazz Night", price=250)

    response = client.put(
        f"/api/events/{event['id']}", json=changed, headers=admin_headers
    )

    assert response.status_code == 200
    assert (response.json()["name"], response.json()["price"]) == ("Jazz Night", 250)


def test_update_cannot_take_another_events_code(client, admin_headers, create_event):
    create_event(code="FIRST")
    second = create_event(code="SECOND")

    response = client.put(
        f"/api/events/{second['id']}",
        json=event_data(code="first"),
        headers=admin_headers,
    )

    assert response.status_code == 409


def test_admin_can_delete_an_event(client, admin_headers, create_event):
    event = create_event()

    response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

    assert response.status_code == 204
    assert codes(client.get("/api/events", headers=admin_headers)) == []


def test_update_and_delete_are_admin_only(client, user_headers, create_event):
    url = f"/api/events/{create_event()['id']}"

    assert client.put(url, json=event_data(), headers=user_headers).status_code == 403
    assert client.delete(url, headers=user_headers).status_code == 403


def test_update_or_delete_unknown_event_is_not_found(client, admin_headers):
    url = "/api/events/999"

    assert client.put(url, json=event_data(), headers=admin_headers).status_code == 404
    assert client.delete(url, headers=admin_headers).status_code == 404


def test_admin_can_add_seats(client, admin_headers, create_event):
    event = create_event(seats_available=5)

    response = client.post(
        f"/api/events/{event['id']}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["seats_available"] == 55


@pytest.mark.parametrize("seats", [0, -5, 2.5])
def test_added_seats_must_be_a_positive_whole_number(
    client, admin_headers, create_event, seats
):
    url = f"/api/events/{create_event()['id']}/add-seats"

    response = client.post(url, json={"seats": seats}, headers=admin_headers)

    assert response.status_code == 422


def test_only_admins_can_add_seats(client, user_headers, create_event):
    url = f"/api/events/{create_event()['id']}/add-seats"

    assert client.post(url, json={"seats": 5}, headers=user_headers).status_code == 403


def test_event_with_bookings_cannot_be_deleted(client, admin_headers, create_event):
    url = f"/api/events/{create_event()['id']}"
    client.post(f"{url}/book", json={"tickets": 1}, headers=admin_headers)

    response = client.delete(url, headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["detail"] == "Event has bookings and cannot be deleted"
