from app.seed_admin import seed_admin
from app.services.auth_service import authenticate


def test_seeding_creates_an_admin_who_can_log_in(client):
    with client.app.state.session_factory() as db:
        seed_admin(db, "boss@example.com", "boss-pass-123")

        assert authenticate(db, "boss@example.com", "boss-pass-123").is_admin


def test_seeding_is_idempotent_and_promotes_an_existing_user(client, user_headers):
    with client.app.state.session_factory() as db:
        seed_admin(db, "user@example.com", "ignored-password")
        seed_admin(db, "user@example.com", "ignored-password")

    assert client.get("/api/auth/me", headers=user_headers).json()["is_admin"] is True
