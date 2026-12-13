"""Business rules for cancelling a booking."""
from tests.conftest import event_payload, in_days
from tests.test_booking import book, seats_of


def cancel(client, headers, booking_id):
    return client.post(f"/api/bookings/{booking_id}/cancel", headers=headers)


def booked(client, headers, create_event, tickets=4):
    event = create_event(seats_available=10)
    return event, book(client, headers, event["id"], tickets).json()


def test_owner_can_cancel_and_the_seats_are_returned(client, create_event, user_headers):
    _, booking = booked(client, user_headers, create_event)
    assert booking["can_cancel"] is True

    response = cancel(client, user_headers, booking["id"])

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"
    assert response.json()["can_cancel"] is False
    assert seats_of(client, user_headers) == 10


def test_only_the_owner_can_cancel(client, create_event, user_headers, other_user_headers, admin_headers):
    _, booking = booked(client, user_headers, create_event)

    for headers in (other_user_headers, admin_headers):
        assert cancel(client, headers, booking["id"]).status_code == 403
    assert seats_of(client, user_headers) == 6


def test_a_booking_cannot_be_cancelled_twice(client, create_event, user_headers):
    _, booking = booked(client, user_headers, create_event)
    cancel(client, user_headers, booking["id"])

    response = cancel(client, user_headers, booking["id"])

    assert response.status_code == 400
    assert "already cancelled" in response.json()["detail"]
    assert seats_of(client, user_headers) == 10


def test_cannot_cancel_after_the_event_has_started(client, create_event, user_headers, admin_headers):
    event, booking = booked(client, user_headers, create_event)
    started = event_payload(date_time=in_days(-1), seats_available=6)
    client.put(f"/api/events/{event['id']}", json=started, headers=admin_headers)

    response = cancel(client, user_headers, booking["id"])

    assert response.status_code == 400
    assert "already started" in response.json()["detail"]
    assert seats_of(client, user_headers) == 6
    assert client.get("/api/bookings/me", headers=user_headers).json()[0]["can_cancel"] is False


def test_cancelling_a_missing_booking_returns_404(client, user_headers):
    assert cancel(client, user_headers, 999).status_code == 404


def test_cancel_requires_authentication(client):
    assert client.post("/api/bookings/1/cancel").status_code == 401
