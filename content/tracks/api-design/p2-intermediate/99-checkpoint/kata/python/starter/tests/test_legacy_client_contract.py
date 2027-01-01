"""What the mobile app (still on the first version of the API) relies on. It is a consumer
contract: every expectation here must keep passing, whatever the server becomes."""

import pytest
from api import create_app
from customers import CustomerStore
from fastapi.testclient import TestClient


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(CustomerStore()))


def test_reads_a_customer_with_name_email_phone_and_status(client):
    response = client.get("/customers/1")
    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "name": "Ada Lovelace",
        "email": "ada@example.com",
        "phone": "+44 20 7946 0001",
        "status": "ACTIVE",
    }


def test_the_email_is_the_primary_one(client):
    assert client.get("/customers/2").json()["email"] == "linus@example.org"


def test_the_status_is_one_of_the_two_values_the_app_knows(client):
    assert client.get("/customers/3").json()["status"] == "INACTIVE"


def test_signs_up_a_customer_with_name_email_and_phone(client):
    signup = {"name": "Alan Turing", "email": "alan@example.com", "phone": "+44 161 000 0000"}
    response = client.post("/customers", json=signup)
    assert response.status_code == 201
    assert "/customers/" in response.headers["Location"]
    assert response.json() == {"id": 4, **signup, "status": "ACTIVE"}


def test_a_missing_customer_is_404(client):
    assert client.get("/customers/424242").status_code == 404
