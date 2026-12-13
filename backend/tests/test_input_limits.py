"""Hostile or absurd input must be rejected with a 400, never crash the server."""
import pytest

from tests.conftest import event_payload

HUGE = 10**30


@pytest.mark.parametrize(
    "method, path, body",
    [
        ("put", f"/api/events/{HUGE}", event_payload()),
        ("delete", f"/api/events/{HUGE}", None),
        ("post", f"/api/events/{HUGE}/book", {"tickets": 1}),
        ("post", f"/api/events/{HUGE}/add-seats", {"seats": 1}),
        ("post", f"/api/bookings/{HUGE}/cancel", None),
    ],
)
def test_ids_beyond_the_database_range_are_rejected(client, admin_headers, method, path, body):
    response = client.request(method, path, json=body, headers=admin_headers)

    assert response.status_code == 400


def test_an_enormous_ticket_count_is_rejected(client, create_event, user_headers):
    event = create_event()

    response = client.post(f"/api/events/{event['id']}/book", json={"tickets": HUGE}, headers=user_headers)

    assert response.status_code == 400


def test_a_date_that_cannot_be_converted_to_utc_is_rejected(client, admin_headers):
    edge = "9999-12-31T23:00:00-05:00"

    created = client.post("/api/events", json=event_payload(date_time=edge), headers=admin_headers)
    searched = client.get("/api/events/search", params={"date_to": edge}, headers=admin_headers)

    assert created.status_code == 400
    assert searched.status_code == 400


@pytest.mark.parametrize("price", [1e308, 10.999])
def test_unreasonable_ticket_prices_are_rejected(client, admin_headers, price):
    response = client.post("/api/events", json=event_payload(ticket_price=price), headers=admin_headers)

    assert response.status_code == 400


@pytest.mark.parametrize(
    "query", ["price_min=10&price_max=1", "date_from=2031-02-01&date_to=2031-01-01"]
)
def test_inverted_search_ranges_are_explained(client, user_headers, query):
    response = client.get(f"/api/events/search?{query}", headers=user_headers)

    assert response.status_code == 400
    assert "must not be after" in response.json()["detail"]


def test_a_password_bcrypt_would_silently_truncate_is_rejected(client):
    credentials = {"email": "long@example.com", "password": "é" * 50}  # 100 bytes

    assert client.post("/api/auth/register", json=credentials).status_code == 400
