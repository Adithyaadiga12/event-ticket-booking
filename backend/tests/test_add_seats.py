import pytest


def add_seats(client, headers, event_id, seats):
    return client.post(f"/api/events/{event_id}/add-seats", json={"seats": seats}, headers=headers)


def test_admin_can_add_seats(client, create_event, admin_headers):
    event = create_event(seats_available=5)

    response = add_seats(client, admin_headers, event["id"], 50)

    assert response.status_code == 200
    assert response.json()["seats_available"] == 55


@pytest.mark.parametrize("seats", [0, -10, 2.5, "5", None])
def test_invalid_seat_counts_are_rejected(client, create_event, admin_headers, seats):
    event = create_event(seats_available=5)

    assert add_seats(client, admin_headers, event["id"], seats).status_code == 400
    assert client.get("/api/events", headers=admin_headers).json()[0]["seats_available"] == 5


def test_non_admin_cannot_add_seats(client, create_event, user_headers):
    event = create_event()

    assert add_seats(client, user_headers, event["id"], 5).status_code == 403


def test_adding_seats_to_a_missing_event_returns_404(client, admin_headers):
    assert add_seats(client, admin_headers, 999, 5).status_code == 404


def test_add_seats_requires_authentication(client):
    assert client.post("/api/events/1/add-seats", json={"seats": 1}).status_code == 401
