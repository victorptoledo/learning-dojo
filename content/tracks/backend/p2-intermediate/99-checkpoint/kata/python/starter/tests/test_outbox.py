from api import create_app
from database import Database
from fastapi.testclient import TestClient
from order_service import OrderService


def test_an_order_is_placed():
    client = TestClient(create_app(OrderService(Database())))
    response = client.post("/orders", json={"customer": "visible", "totalCents": 100})
    assert (response.status_code, response.json()) == (201, {"id": 1})
