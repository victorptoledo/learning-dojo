import pytest
from api import create_app
from events import EventStore
from fastapi.testclient import TestClient


@pytest.fixture
def store() -> EventStore:
    return EventStore()


@pytest.fixture
def client(store) -> TestClient:
    return TestClient(create_app(store), raise_server_exceptions=False)


def newest_first(type=None):
    """The seeded ids, computed from how EventStore seeds them."""
    kinds = ("order.created", "order.paid", "order.shipped")
    ids = [i for i in range(1, 51) if type in (None, kinds[i % 3])]
    return sorted(ids, key=lambda i: (i * 7 % 50 // 2, i), reverse=True)


def page(client, **params):
    response = client.get("/events", params=params)
    assert response.status_code == 200, response.text
    return response


def walk(client, between=lambda: None, **params):
    """Every id from the first page to the last."""
    body = page(client, **params).json()
    seen = [event["id"] for event in body["data"]]
    between()
    for _ in range(200):
        if body["nextCursor"] is None:
            break
        body = page(client, **params, cursor=body["nextCursor"]).json()
        seen += [event["id"] for event in body["data"]]
    return seen


def problem(response, kind):
    assert response.status_code == 400, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")
    assert response.json()["type"] == f"https://api.dojo.example/problems/{kind}"
    return response.json()


def test_the_feed_is_newest_first_by_time_then_id(client):
    assert walk(client, limit=100) == newest_first()


def test_walking_small_pages_visits_every_event_once_in_order(client):
    assert walk(client, type="order.paid", limit=3) == newest_first("order.paid")


def test_events_between_two_pages_neither_repeat_nor_hide_older_ones(client, store):
    def three_arrive():
        store.append("order.created", "order-9001")
        store.append("order.paid", "order-9001")
        store.append("order.created", "order-9002")

    assert walk(client, three_arrive, limit=7) == newest_first()


def test_the_cursor_is_opaque_and_comes_with_a_next_link(client):
    first = page(client, type="order.shipped", limit=4)
    cursor = first.json()["nextCursor"]
    assert not cursor.isdigit()
    assert "offset" not in cursor
    link = first.headers["Link"]
    assert link.startswith("<http")
    assert link.endswith('rel="next"')
    for kept in (f"cursor={cursor}", "type=order.shipped", "limit=4"):
        assert kept in link


def test_the_last_page_has_a_null_cursor_and_no_link(client):
    last = page(client, type="order.shipped", limit=100)
    assert last.json()["nextCursor"] is None
    assert "Link" not in last.headers
    assert len(last.json()["data"]) == len(newest_first("order.shipped"))


def test_a_page_that_ends_exactly_at_the_last_event_is_the_last(client):
    assert page(client, limit=50).json()["nextCursor"] is None


def test_a_cursor_only_works_with_the_filter_it_was_issued_for(client):
    cursor = page(client, type="order.paid", limit=2).json()["nextCursor"]
    other = client.get("/events", params={"type": "order.shipped", "cursor": cursor})
    problem(other, "invalid-cursor")
    problem(client.get("/events", params={"cursor": cursor}), "invalid-cursor")
    page(client, type="order.paid", limit=2, cursor=cursor)


@pytest.mark.parametrize("cursor", ["%%%", "aGVsbG8", "12", "djF8eHx5fHo"])
def test_a_garbage_or_tampered_cursor_is_a_400_problem(client, cursor):
    problem(client.get("/events", params={"cursor": cursor}), "invalid-cursor")


def test_the_limit_is_between_1_and_100_with_a_default_of_20(client):
    assert len(page(client).json()["data"]) == 20
    for limit in (0, 101):
        body = problem(client.get("/events", params={"limit": limit}), "invalid-parameter")
        assert body["parameter"] == "limit"
