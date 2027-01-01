import pytest
from api import create_app
from fastapi.testclient import TestClient
from payments import Gateway, Ticker

PAYMENT = {"account": "acct-1", "amountCents": 1000}


@pytest.fixture
def client() -> TestClient:
    return TestClient(create_app(Gateway(), Ticker()))


def test_a_payment_with_a_key_is_created(client):
    headers = {"X-Api-Key": "shop-1", "Idempotency-Key": "visible-1"}
    assert client.post("/payments", json=PAYMENT, headers=headers).status_code == 201


def test_a_payment_without_a_key_is_refused(client):
    headers = {"X-Api-Key": "shop-1"}
    assert client.post("/payments", json=PAYMENT, headers=headers).status_code == 400
