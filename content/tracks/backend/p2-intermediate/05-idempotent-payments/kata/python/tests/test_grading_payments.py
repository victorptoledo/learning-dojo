import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from api import create_app
from fastapi.testclient import TestClient
from gateway import FakeGateway
from payment_service import PaymentService
from payment_store import PaymentStore


class BlockedGateway:
    """Charges only once the test lets it."""

    def __init__(self):
        self.started = threading.Event()
        self.release = threading.Event()

    def charge(self, account, amount_cents):
        self.started.set()
        assert self.release.wait(10)
        return "ch_late"


def serve(gateway) -> TestClient:
    app = create_app(PaymentService(gateway, PaymentStore()))
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture
def gateway():
    return FakeGateway()


@pytest.fixture
def client(gateway) -> TestClient:
    return serve(gateway)


def pay(client, key, cents=2500, account="acct-1"):
    headers = {} if key is None else {"Idempotency-Key": key}
    return client.post(
        "/payments", json={"account": account, "amountCents": cents}, headers=headers
    )


def test_a_first_request_charges_once_and_creates_the_payment(client, gateway):
    response = pay(client, "key-first")
    assert response.status_code == 201
    assert response.headers["Idempotent-Replayed"] == "false"
    payment = response.json()
    assert response.headers["Location"].endswith(f"/payments/{payment['id']}")
    assert (payment["amountCents"], payment["chargeId"]) == (2500, "ch_1")
    assert gateway.charges == 1


def test_a_retry_with_the_same_key_replays_without_charging_again(client, gateway):
    first = pay(client, "key-retry")
    second = pay(client, " key-retry ")
    assert (second.status_code, second.headers["Idempotent-Replayed"]) == (201, "true")
    assert second.json() == first.json()
    assert gateway.charges == 1, "the retry must not charge"


def test_reusing_a_key_for_another_request_is_422(client, gateway):
    assert pay(client, "key-reuse", 1000).status_code == 201
    for cents, account in (9999, "acct-1"), (1000, "acct-2"):
        reused = pay(client, "key-reuse", cents, account)
        assert reused.status_code == 422
        assert reused.json()["detail"] == "this Idempotency-Key was used for a different request"
    assert gateway.charges == 1


def test_different_keys_are_different_payments(client, gateway):
    assert pay(client, "key-a").json()["id"] != pay(client, "key-b").json()["id"]
    assert gateway.charges == 2


def test_a_declined_charge_is_402_and_replays_as_402_without_charging(client, gateway):
    for _ in range(2):
        declined = pay(client, "key-declined", 1013)
        assert declined.status_code == 402
        assert declined.json()["detail"] == "card declined for acct-1"
    assert gateway.charges == 1


def test_the_key_is_required_and_the_body_validated(client, gateway):
    assert pay(client, None).status_code == 400
    assert pay(client, " ").status_code == 400
    assert pay(client, "key-invalid", account=" ").status_code == 400
    assert pay(client, "key-invalid", cents=-5).status_code == 400
    assert gateway.charges == 0


def test_while_the_first_request_runs_a_repeat_is_409_and_another_request_422():
    gateway = BlockedGateway()
    client = serve(gateway)
    with ThreadPoolExecutor() as threads:
        first = threads.submit(pay, client, "key-slow")
        try:
            assert gateway.started.wait(10)
            assert pay(client, "key-slow").status_code == 409
            assert pay(client, "key-slow", 9999).status_code == 422
        finally:
            gateway.release.set()
        assert first.result().status_code == 201
    assert pay(client, "key-slow").headers["Idempotent-Replayed"] == "true"


def test_concurrent_requests_with_one_key_charge_exactly_once(client, gateway):
    with ThreadPoolExecutor(10) as threads:
        statuses = [
            r.status_code for r in threads.map(lambda _: pay(client, "key-race"), range(10))
        ]
    assert gateway.charges == 1, statuses
    assert set(statuses) <= {201, 409}
    assert 201 in statuses
    again = pay(client, "key-race")
    assert (again.status_code, again.headers["Idempotent-Replayed"]) == (201, "true")
