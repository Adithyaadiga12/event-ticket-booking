import os
from datetime import datetime, timedelta, timezone

os.environ.setdefault("BCRYPT_ROUNDS", "4")  # cheap hashing keeps the suite fast

import pytest
from fastapi.testclient import TestClient

from app.main import create_app  # noqa: E402
from app.services.auth_service import register_user  # noqa: E402


@pytest.fixture
def client(tmp_path):
    """A client backed by a fresh file-based SQLite database for every test."""
    app = create_app(f"sqlite:///{tmp_path / 'test.db'}")
    with TestClient(app) as test_client:
        yield test_client


def auth_headers(client, email="user@example.com", password="s3cret-pass"):
    """Register (if needed) and log in, returning the Authorization header."""
    credentials = {"email": email, "password": password}
    client.post("/api/auth/register", json=credentials)
    token = client.post("/api/auth/login", json=credentials).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def user_headers(client):
    return auth_headers(client)


@pytest.fixture
def other_user_headers(client):
    return auth_headers(client, email="other@example.com")


@pytest.fixture
def admin_headers(client):
    with client.app.state.session_factory() as db:
        register_user(db, "admin@example.com", "admin-pass-123", is_admin=True)
    return auth_headers(client, "admin@example.com", "admin-pass-123")


def event_payload(**overrides):
    payload = {
        "event_code": "ROCK-01",
        "name": "Rock Night",
        "venue": "Palace Grounds",
        "category": "concert",
        "date_time": (datetime.now(timezone.utc) + timedelta(days=10)).isoformat(),
        "ticket_price": 500,
        "seats_available": 100,
    }
    return {**payload, **overrides}


@pytest.fixture
def create_event(client, admin_headers):
    def _create(**overrides):
        response = client.post("/api/events", json=event_payload(**overrides), headers=admin_headers)
        assert response.status_code == 201, response.text
        return response.json()

    return _create


def in_days(days):
    return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()
