import re
from urllib.parse import parse_qs, urlsplit

import pytest
from api import create_app
from fastapi.testclient import TestClient
from orders import OrderStore

TYPE = "https://api.dojo.example/problems/"


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(OrderStore()), raise_server_exceptions=False)


def ids(client, query):
    response = client.get(f"/orders?{query}")
    assert response.status_code == 200, response.text
    return [order["id"] for order in response.json()["items"]]


def problem(response, status, kind):
    assert response.status_code == status, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")
    body = response.json()
    assert (body["status"], body["type"]) == (status, TYPE + kind)
    return body


def links(client, query):
    """rel -> the query parameters of its URL."""
    header = client.get(f"/orders?{query}").headers["Link"]
    pairs = re.findall(r'<([^>]+)>;\s*rel="(\w+)"', header)
    assert all(url.startswith("http") for url, _ in pairs)
    return {
        rel: {name: values[0] for name, values in parse_qs(urlsplit(url).query).items()}
        for url, rel in pairs
    }


def test_the_default_page_is_page_1_of_10_by_id_with_totals(client):
    page = client.get("/orders").json()
    assert [order["id"] for order in page.pop("items")] == list(range(1, 11))
    assert page == {"page": 1, "size": 10, "totalItems": 30, "totalPages": 3}


def test_the_collection_is_filtered_by_status_and_customer(client):
    page = client.get("/orders?status=SHIPPED").json()
    assert {order["status"] for order in page["items"]} == {"SHIPPED"}
    assert (page["totalItems"], page["totalPages"]) == (8, 1)
    assert ids(client, "status=SHIPPED&customer=cust-1") == [6, 18, 30]
    assert ids(client, "customer=nobody") == []


def test_sort_descending_with_a_minus_and_page_through_the_result(client):
    query = "status=SHIPPED&sort=-createdAt&size=3"
    assert ids(client, query) == [2, 10, 18]
    assert ids(client, query + "&page=2") == [26, 6, 14]
    assert ids(client, query + "&page=3") == [22, 30]


def test_sort_by_several_fields_in_order(client):
    assert ids(client, "status=SHIPPED&sort=totalCents,-id") == [30, 10, 26, 6, 22, 2, 18, 14]


def test_ties_are_broken_by_ascending_id_even_when_descending(client):
    assert ids(client, "status=SHIPPED&sort=-totalCents") == [14, 18, 2, 22, 6, 26, 10, 30]


def test_a_page_past_the_end_is_an_empty_page_not_an_error(client):
    response = client.get("/orders?status=SHIPPED&size=5&page=7")
    assert response.status_code == 200
    assert response.json() == {
        "items": [],
        "page": 7,
        "size": 5,
        "totalItems": 8,
        "totalPages": 2,
    }


def test_the_links_point_to_the_neighbours_and_keep_the_filters(client):
    kept = {"status": "PAID", "size": "3"}
    assert links(client, "status=PAID&size=3&page=2") == {
        "first": {**kept, "page": "1"},
        "prev": {**kept, "page": "1"},
        "next": {**kept, "page": "3"},
        "last": {**kept, "page": "3"},
    }


def test_the_last_page_has_no_next_link_and_the_first_no_prev(client):
    assert links(client, "status=PAID&size=3&page=3").keys() == {"first", "prev", "last"}
    first = links(client, "status=PAID&size=3")
    assert first.keys() == {"first", "next", "last"}
    assert first["next"]["page"] == "2"


@pytest.mark.parametrize(
    ("query", "parameter"),
    [
        ("sort=price", "sort"),
        ("sort=-secret", "sort"),
        ("size=101", "size"),
        ("size=0", "size"),
        ("page=0", "page"),
        ("status=LOST", "status"),
    ],
)
def test_bad_query_parameters_are_400_problems_naming_the_parameter(client, query, parameter):
    body = problem(client.get(f"/orders?{query}"), 400, "invalid-parameter")
    assert body["title"] == "Invalid query parameter"
    assert body["parameter"] == parameter


def test_a_page_that_is_not_a_number_is_400(client):
    assert client.get("/orders?page=two").status_code == 400


def test_one_order_and_a_missing_one(client):
    order = client.get("/orders/7").json()
    assert (order["id"], order["customer"], order["totalCents"]) == (7, "cust-2", 2000)
    body = problem(client.get("/orders/999999"), 404, "order-not-found")
    assert body["title"] == "Order not found"
    assert body["detail"] == "order 999999 does not exist"
    assert body["instance"] == "/orders/999999"


def test_placing_an_order_is_201_with_location(client):
    response = client.post("/orders", json={"customer": "cust-9", "totalCents": 4200})
    assert response.status_code == 201
    assert response.headers["Location"].endswith("/orders/31")
    assert response.json()["status"] == "PENDING"
    assert client.get("/orders/31").json()["customer"] == "cust-9"


def test_an_invalid_order_is_a_400_validation_problem(client):
    response = client.post("/orders", json={"customer": " ", "totalCents": 0})
    body = problem(response, 400, "validation-error")
    assert body["title"] == "Invalid request"
    assert body["detail"] == "the request has 2 invalid fields"
    assert [error["pointer"] for error in body["errors"]] == ["#/customer", "#/totalCents"]


def test_cancelling_is_a_state_change_on_its_own_resource_and_can_be_repeated(client):
    for _ in range(2):
        response = client.post("/orders/1/cancellation")
        assert (response.status_code, response.json()["status"]) == (200, "CANCELLED")
    assert client.get("/orders/1").json()["status"] == "CANCELLED"


def test_a_shipped_order_cannot_be_cancelled(client):
    body = problem(client.post("/orders/2/cancellation"), 409, "order-not-cancellable")
    assert body["title"] == "Order cannot be cancelled"
    assert body["detail"] == "order 2 is SHIPPED and can no longer be cancelled"
    assert client.get("/orders/2").json()["status"] == "SHIPPED"
