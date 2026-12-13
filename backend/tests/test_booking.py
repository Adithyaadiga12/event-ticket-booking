import pytest

from tests.conftest import event_payload, in_days


def book(client, headers, event_id, tickets):
    return client.post(f"/api/events/{event_id}/book", json={"tickets": tickets}, headers=headers)


def seats_of(client, headers, event_code="ROCK-01"):
    events = client.get("/api/events/search", headers=headers).json()
    return next(e["seats_available"] for e in events if e["event_code"] == event_code)


def test_booking_stores_a_record_and_reduces_seats(client, create_event, user_headers):
    event = create_event(seats_available=10, ticket_price=250)

    response = book(client, user_headers, event["id"], 3)

    assert response.status_code == 201
    booking = response.json()
    assert booking["event_id"] == event["id"]
    assert booking["user_id"] > 0
    assert booking["tickets"] == 3
    assert booking["total_price"] == 750
    assert booking["status"] == "confirmed"
    assert booking["booked_at"].endswith("Z")
    assert seats_of(client, user_headers) == 7


def test_all_remaining_seats_can_be_booked(client, create_event, user_headers):
    event = create_event(seats_available=2)

    assert book(client, user_headers, event["id"], 2).status_code == 201
    assert seats_of(client, user_headers) == 0


@pytest.mark.parametrize("tickets", [0, -1, 1.5, 2.0, "2", True, None, 11])
def test_invalid_ticket_counts_are_rejected_and_seats_unchanged(client, create_event, user_headers, tickets):
    event = create_event(seats_available=10)

    response = book(client, user_headers, event["id"], tickets)

    assert response.status_code == 400
    assert response.json()["detail"]
    assert seats_of(client, user_headers) == 10
    assert client.get("/api/bookings/me", headers=user_headers).json() == []


def test_past_events_cannot_be_booked(client, create_event, user_headers):
    event = create_event(date_time=in_days(-1))

    response = book(client, user_headers, event["id"], 1)

    assert response.status_code == 400
    assert "already started" in response.json()["detail"]
    assert seats_of(client, user_headers) == 100


def test_booking_a_missing_event_returns_404(client, user_headers):
    assert book(client, user_headers, 999, 1).status_code == 404


def test_booking_requires_authentication(client):
    assert client.post("/api/events/1/book", json={"tickets": 1}).status_code == 401
    assert client.get("/api/bookings/me").status_code == 401


def test_total_price_is_fixed_at_booking_time(client, create_event, user_headers, admin_headers):
    event = create_event(ticket_price=100)
    book(client, user_headers, event["id"], 2)

    client.put(f"/api/events/{event['id']}", json=event_payload(ticket_price=999), headers=admin_headers)

    assert client.get("/api/bookings/me", headers=user_headers).json()[0]["total_price"] == 200


def test_users_only_see_their_own_bookings_with_event_details(client, create_event, user_headers, other_user_headers):
    event = create_event()
    book(client, user_headers, event["id"], 1)

    mine = client.get("/api/bookings/me", headers=user_headers).json()

    assert len(mine) == 1
    assert mine[0]["event"]["name"] == "Rock Night"
    assert client.get("/api/bookings/me", headers=other_user_headers).json() == []


def test_an_event_with_bookings_cannot_be_deleted(client, create_event, user_headers, admin_headers):
    event = create_event()
    book(client, user_headers, event["id"], 1)

    response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

    assert response.status_code == 409
    assert len(client.get("/api/bookings/me", headers=user_headers).json()) == 1
