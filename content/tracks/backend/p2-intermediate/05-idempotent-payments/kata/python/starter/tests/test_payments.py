from api import create_app
from fastapi.testclient import TestClient
from gateway import FakeGateway
from payment_service import PaymentService
from payment_store import PaymentStore


def test_a_payment_is_created():
    client = TestClient(create_app(PaymentService(FakeGateway(), PaymentStore())))
    response = client.post(
        "/payments",
        json={"account": "acct-v", "amountCents": 100},
        headers={"Idempotency-Key": "key-visible"},
    )
    assert response.status_code == 201
