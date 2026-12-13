from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_register_creates_user_without_exposing_password():
    response = client.post(
        "/api/auth/register",
        json={"email": "asha@example.com", "password": "Secret123!"},
    )

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "asha@example.com"
    assert body["role"] == "user"
    assert "password" not in body


def test_register_rejects_duplicate_email_ignoring_case():
    client.post(
        "/api/auth/register",
        json={"email": "asha@example.com", "password": "Secret123!"},
    )

    response = client.post(
        "/api/auth/register",
        json={"email": "ASHA@example.com", "password": "Secret123!"},
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Email already registered"
