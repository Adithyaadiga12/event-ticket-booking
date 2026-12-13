from tests.conftest import event_payload, in_days


def test_admin_can_create_an_event(client, admin_headers):
    response = client.post("/api/events", json=event_payload(), headers=admin_headers)

    assert response.status_code == 201
    body = response.json()
    assert body["id"] > 0
    assert body["event_code"] == "ROCK-01"
    assert body["seats_available"] == 100
    assert body["date_time"].endswith("Z")


def test_listing_returns_only_upcoming_events_soonest_first(client, create_event, user_headers):
    create_event(event_code="LATER", date_time=in_days(20))
    create_event(event_code="PAST", date_time=in_days(-1))
    create_event(event_code="SOON", date_time=in_days(2))

    response = client.get("/api/events", headers=user_headers)

    assert [event["event_code"] for event in response.json()] == ["SOON", "LATER"]


def test_admin_can_update_an_event(client, create_event, admin_headers):
    event = create_event()

    response = client.put(
        f"/api/events/{event['id']}",
        json=event_payload(name="Jazz Night", ticket_price=750),
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Jazz Night"
    assert response.json()["ticket_price"] == 750


def test_admin_can_delete_an_event(client, create_event, admin_headers):
    event = create_event()

    response = client.delete(f"/api/events/{event['id']}", headers=admin_headers)

    assert response.status_code == 204
    assert client.get("/api/events", headers=admin_headers).json() == []


def test_updating_or_deleting_a_missing_event_returns_404(client, admin_headers):
    assert client.put("/api/events/999", json=event_payload(), headers=admin_headers).status_code == 404
    assert client.delete("/api/events/999", headers=admin_headers).status_code == 404


def test_non_admin_cannot_manage_events(client, create_event, user_headers):
    event = create_event()

    assert client.post("/api/events", json=event_payload(event_code="X"), headers=user_headers).status_code == 403
    assert client.put(f"/api/events/{event['id']}", json=event_payload(), headers=user_headers).status_code == 403
    assert client.delete(f"/api/events/{event['id']}", headers=user_headers).status_code == 403


def test_event_endpoints_require_authentication(client):
    assert client.get("/api/events").status_code == 401
    assert client.post("/api/events", json=event_payload()).status_code == 401
    assert client.put("/api/events/1", json=event_payload()).status_code == 401
    assert client.delete("/api/events/1").status_code == 401


def test_event_fields_are_validated(client, admin_headers):
    for invalid in (
        {"category": "circus"},
        {"ticket_price": -1},
        {"seats_available": -5},
        {"name": "   "},
    ):
        response = client.post("/api/events", json=event_payload(**invalid), headers=admin_headers)
        assert response.status_code == 400, invalid
