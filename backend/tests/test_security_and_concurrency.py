"""Guards for behaviour that the design already provides."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import jwt

from app.core import config


def bearer(claims, key=None):
    token = jwt.encode(claims, key or config.SECRET_KEY, "HS256")
    return {"Authorization": f"Bearer {token}"}


def test_expired_and_forged_tokens_are_refused(client, user_headers):
    now = datetime.now(timezone.utc)
    expired = bearer({"sub": "1", "exp": now - timedelta(minutes=1)})
    forged = bearer({"sub": "1", "exp": now + timedelta(hours=1)}, key="x" * 32)

    assert client.get("/api/events", headers=expired).status_code == 401
    assert client.get("/api/events", headers=forged).status_code == 401


def test_simultaneous_buyers_cannot_oversell(client, create_event, user_headers):
    event = create_event(seats_available=3)
    url = f"/api/events/{event['id']}/book"

    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = list(pool.map(
            lambda _: client.post(url, json={"tickets": 1}, headers=user_headers).status_code, range(12)
        ))

    assert codes.count(201) == 3
    assert codes.count(400) == 9
    assert client.get("/api/events", headers=user_headers).json()[0]["seats_available"] == 0


def test_simultaneous_cancellations_return_the_seats_once(client, create_event, user_headers):
    event = create_event(seats_available=5)
    booking = client.post(f"/api/events/{event['id']}/book", json={"tickets": 2}, headers=user_headers).json()
    url = f"/api/bookings/{booking['id']}/cancel"

    with ThreadPoolExecutor(max_workers=8) as pool:
        codes = list(pool.map(lambda _: client.post(url, headers=user_headers).status_code, range(8)))

    assert codes.count(200) == 1
    assert client.get("/api/events", headers=user_headers).json()[0]["seats_available"] == 5
