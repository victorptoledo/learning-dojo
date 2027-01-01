import pytest
from api import create_app
from catalog import ProductStore
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(ProductStore()))


def test_one_product_is_a_resource_of_its_own(client):
    response = client.get("/products/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Kettle"


def test_creating_a_product_answers_201(client):
    teapot = {"name": "Teapot", "category": "kitchen", "priceCents": 1599}
    assert client.post("/products", json=teapot).status_code == 201
