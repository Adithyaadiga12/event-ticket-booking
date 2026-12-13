import pytest

from app.seed_admin import seed_admin
from app.services.auth_service import authenticate


def test_seeding_creates_an_admin_who_can_log_in(client):
    with client.app.state.session_factory() as db:
        seed_admin(db, "boss@example.com", "boss-pass-123")

        assert authenticate(db, "boss@example.com", "boss-pass-123").is_admin


def test_seeding_is_idempotent_and_promotes_an_existing_user(client, user_headers):
    with client.app.state.session_factory() as db:
        seed_admin(db, "user@example.com", "new-admin-pass")
        seed_admin(db, "user@example.com", "new-admin-pass")

    assert client.get("/api/auth/me", headers=user_headers).json()["is_admin"] is True


def test_promoting_an_account_replaces_its_password(client):
    """Anyone can register the admin email first; they must not keep access."""
    squatter = {"email": "boss@example.com", "password": "squatter-pass"}
    client.post("/api/auth/register", json=squatter)

    with client.app.state.session_factory() as db:
        seed_admin(db, "boss@example.com", "boss-pass-123")

    assert client.post("/api/auth/login", json=squatter).status_code == 401


@pytest.mark.parametrize("email, password", [("boss@example.com", "abc"), ("boss", "boss-pass-123")])
def test_seeding_refuses_credentials_that_could_never_log_in(client, email, password):
    with client.app.state.session_factory() as db:
        with pytest.raises(ValueError):
            seed_admin(db, email, password)
