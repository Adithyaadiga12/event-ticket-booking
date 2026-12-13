import pytest

from tests.conftest import in_days


@pytest.fixture
def catalogue(create_event):
    create_event(event_code="A", name="Rock Night", venue="Palace Grounds",
                 category="concert", ticket_price=500, date_time="2031-01-10T18:00:00Z")
    create_event(event_code="B", name="PyCon India", venue="NIMHANS Hall",
                 category="conference", ticket_price=1500, date_time="2031-02-15T09:00:00Z")
    create_event(event_code="C", name="Cricket Final", venue="Chinnaswamy Stadium",
                 category="sports", ticket_price=2500, date_time="2031-03-20T14:00:00Z")


def codes(client, headers, **params):
    response = client.get("/api/events/search", params=params, headers=headers)
    assert response.status_code == 200, response.text
    return [event["event_code"] for event in response.json()]


@pytest.mark.parametrize(
    "params, expected",
    [
        ({}, ["A", "B", "C"]),
        ({"name": "rock"}, ["A"]),
        ({"venue": "hall"}, ["B"]),
        ({"category": "sports"}, ["C"]),
        ({"price_min": 1000}, ["B", "C"]),
        ({"price_max": 1500}, ["A", "B"]),
        ({"date_from": "2031-02-01"}, ["B", "C"]),
        ({"date_to": "2031-02-15"}, ["A", "B"]),
        ({"date_from": "2031-02-15T10:00:00Z"}, ["C"]),
        ({"name": "c", "price_max": 2000}, ["A", "B"]),
        ({"name": "nothing"}, []),
    ],
)
def test_search_filters(client, catalogue, user_headers, params, expected):
    assert codes(client, user_headers, **params) == expected


def test_search_treats_wildcard_characters_literally(client, catalogue, user_headers):
    assert codes(client, user_headers, name="%") == []


def test_search_includes_past_events(client, create_event, user_headers):
    create_event(event_code="OLD", date_time=in_days(-5))

    assert codes(client, user_headers) == ["OLD"]


def test_search_rejects_malformed_dates_and_categories(client, user_headers):
    for params in ({"date_from": "soon"}, {"category": "circus"}):
        response = client.get("/api/events/search", params=params, headers=user_headers)
        assert response.status_code == 400


def test_search_requires_authentication(client):
    assert client.get("/api/events/search").status_code == 401


def test_search_honours_the_offset_of_a_midnight_timestamp(client, create_event, user_headers):
    # 20:00 UTC on 14 Feb is already 15 Feb in India.
    create_event(event_code="IST", date_time="2031-02-14T20:00:00Z")

    assert codes(client, user_headers, date_from="2031-02-15T00:00:00+05:30") == ["IST"]
    assert codes(client, user_headers, date_to="2031-02-15T00:00:00+05:30") == []
