import pytest
from api import create_app
from checkout_saga import CheckoutSaga
from fastapi.testclient import TestClient
from flags import SAGA_CHECKOUT, FlagStore
from legacy_checkout import LegacyCheckout
from orders import Orders
from rollout import Rollout
from sagas import SagaStore
from services import FakeInventory, FakePayments, FakeShipping

BOOK = {
    "customerName": "Ada Lovelace",
    "sku": "BOOK",
    "quantity": 1,
    "totalCents": 2500,
    "address": "1 Main St",
}


@pytest.mark.parametrize(("percent", "path"), [(0, "legacy"), (100, "saga")])
def test_the_flag_chooses_who_serves_the_checkout(percent, path):
    flags = FlagStore()
    flags.set(SAGA_CHECKOUT, percent)
    orders = Orders()
    saga = CheckoutSaga(orders, SagaStore(), FakeInventory(), FakePayments(), FakeShipping())
    client = TestClient(create_app(Rollout(flags), saga, LegacyCheckout(orders), orders))
    response = client.post("/checkout", json=BOOK, headers={"X-User": "ada"})
    assert response.status_code == 201
    assert (response.json()["status"], response.json()["path"]) == ("CONFIRMED", path)
