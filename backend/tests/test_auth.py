CREDENTIALS = {"email": "user@example.com", "password": "s3cret-pass"}


def register(client, **overrides):
    return client.post("/api/auth/register", json={**CREDENTIALS, **overrides})


def test_register_creates_a_non_admin_user_without_exposing_the_password(client):
    response = register(client)

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == CREDENTIALS["email"]
    assert body["is_admin"] is False
    assert not {"password", "hashed_password"} & body.keys()


def test_register_ignores_an_attempt_to_self_assign_admin(client):
    assert register(client, is_admin=True).json()["is_admin"] is False


def test_register_rejects_a_duplicate_email_regardless_of_case(client):
    register(client)

    response = register(client, email="USER@example.com")

    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_register_rejects_an_invalid_email(client):
    assert register(client, email="not-an-email").status_code == 400


def test_register_rejects_a_short_password(client):
    assert register(client, password="abc").status_code == 400


def test_login_returns_a_bearer_token(client):
    register(client)

    response = client.post("/api/auth/login", json=CREDENTIALS)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"].count(".") == 2


def test_login_rejects_a_wrong_password(client):
    register(client)

    response = client.post("/api/auth/login", json={**CREDENTIALS, "password": "wrong-pass"})

    assert response.status_code == 401


def test_login_rejects_an_unknown_email(client):
    assert client.post("/api/auth/login", json=CREDENTIALS).status_code == 401


def test_me_returns_the_logged_in_user(client):
    register(client)
    token = client.post("/api/auth/login", json=CREDENTIALS).json()["access_token"]

    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.json()["email"] == CREDENTIALS["email"]


def test_me_requires_a_valid_token(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer junk"}).status_code == 401
