"""Business rule: no two events may share an event code."""
from tests.conftest import event_payload


def test_creating_an_event_with_an_existing_code_is_rejected(client, create_event, admin_headers):
    create_event(event_code="ROCK-01")

    response = client.post("/api/events", json=event_payload(event_code="ROCK-01"), headers=admin_headers)

    assert response.status_code == 400
    assert response.json()["detail"] == "Event code 'ROCK-01' already exists"


def test_event_codes_are_unique_regardless_of_case_and_spacing(client, create_event, admin_headers):
    create_event(event_code="ROCK-01")

    response = client.post("/api/events", json=event_payload(event_code=" rock-01 "), headers=admin_headers)

    assert response.status_code == 400


def test_updating_to_another_events_code_is_rejected_and_changes_nothing(client, create_event, admin_headers):
    create_event(event_code="ROCK-01")
    second = create_event(event_code="JAZZ-01", name="Jazz")

    response = client.put(
        f"/api/events/{second['id']}",
        json=event_payload(event_code="ROCK-01", name="Changed"),
        headers=admin_headers,
    )

    assert response.status_code == 400
    names = {event["name"] for event in client.get("/api/events", headers=admin_headers).json()}
    assert "Changed" not in names


def test_an_event_can_keep_its_own_code_when_updated(client, create_event, admin_headers):
    event = create_event(event_code="ROCK-01")

    response = client.put(f"/api/events/{event['id']}", json=event_payload(), headers=admin_headers)

    assert response.status_code == 200
