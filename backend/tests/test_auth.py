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


def register_and_login(password="Secret123!"):
    client.post(
        "/api/auth/register",
        json={"email": "asha@example.com", "password": "Secret123!"},
    )
    return client.post(
        "/api/auth/login",
        json={"email": "asha@example.com", "password": password},
    )


def test_login_returns_token_that_identifies_the_user():
    response = register_and_login()

    assert response.status_code == 200
    token = response.json()["access_token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json()["email"] == "asha@example.com"


def test_login_rejects_wrong_password():
    assert register_and_login(password="wrong-password").status_code == 401


def test_protected_route_rejects_missing_or_invalid_token():
    assert client.get("/api/auth/me").status_code == 401
    bad = {"Authorization": "Bearer not-a-token"}
    assert client.get("/api/auth/me", headers=bad).status_code == 401


def test_register_rejects_password_longer_than_72_bytes():
    response = client.post(
        "/api/auth/register",
        json={"email": "asha@example.com", "password": "é" * 40},
    )

    assert response.status_code == 422
