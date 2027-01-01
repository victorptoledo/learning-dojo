import pytest
from api import create_app
from events import EventStore
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(EventStore()))


def test_the_first_page_has_twenty_events_and_a_next_cursor(client):
    response = client.get("/events")
    assert response.status_code == 200
    assert len(response.json()["data"]) == 20
    assert isinstance(response.json()["nextCursor"], str)


def test_a_garbage_cursor_is_a_400(client):
    assert client.get("/events", params={"cursor": "not a cursor"}).status_code == 400
