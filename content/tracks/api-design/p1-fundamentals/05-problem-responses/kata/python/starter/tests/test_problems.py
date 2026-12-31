import pytest
from api import create_app
from bank import Bank
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(Bank()), raise_server_exceptions=False)


def test_an_existing_account_is_200(client):
    response = client.get("/accounts/acc-1")
    assert response.status_code == 200
    assert response.json()["owner"] == "Ada"


def test_an_unknown_account_is_a_404_problem(client):
    response = client.get("/accounts/acc-404")
    assert response.status_code == 404
    assert response.headers["Content-Type"] == "application/problem+json"
