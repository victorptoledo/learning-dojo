import pytest
from api import create_app
from fastapi.testclient import TestClient
from orders import OrderStore


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(OrderStore()))


def test_the_first_page_has_ten_orders_by_id(client):
    response = client.get("/orders")
    assert response.status_code == 200
    page = response.json()
    assert [order["id"] for order in page["items"]] == list(range(1, 11))
    assert (page["page"], page["size"]) == (1, 10)


def test_an_unknown_order_is_a_404_problem(client):
    response = client.get("/orders/999999")
    assert response.status_code == 404
    assert response.headers["Content-Type"] == "application/problem+json"
