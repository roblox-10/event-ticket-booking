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
