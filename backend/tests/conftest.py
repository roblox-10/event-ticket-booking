from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.create_admin import create_admin
from app.database import Base, get_db
from app.main import app


@pytest.fixture(autouse=True)
def test_database():
    """Give every test its own empty in-memory database."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine)

    def override_get_db():
        with session_factory() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def client():
    return TestClient(app)


def login_headers(client, email):
    body = {"email": email, "password": "Secret123!"}
    token = client.post("/api/auth/login", json=body).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_headers(client):
    body = {"email": "user@example.com", "password": "Secret123!"}
    client.post("/api/auth/register", json=body)
    return login_headers(client, body["email"])


@pytest.fixture
def admin_headers(client):
    db = next(app.dependency_overrides[get_db]())
    create_admin(db, "admin@example.com", "Secret123!")
    return login_headers(client, "admin@example.com")


def event_data(**overrides):
    """A valid event request body; override any field."""
    data = {
        "code": "ROCK1",
        "name": "Rock Night",
        "venue": "City Arena",
        "category": "concert",
        "starts_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
        "price": 499.50,
        "seats_available": 100,
    }
    data.update(overrides)
    return data


@pytest.fixture
def create_event(client, admin_headers):
    def create(**overrides):
        response = client.post(
            "/api/events", json=event_data(**overrides), headers=admin_headers
        )
        assert response.status_code == 201, response.text
        return response.json()

    return create
