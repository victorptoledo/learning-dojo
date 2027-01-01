"""What the mobile app (and every partner integration) relies on: the contract the API had before
last month's refactoring. It is a consumer contract: every expectation must pass."""

from datetime import date

import pytest
from api import create_app
from billing import InvoiceStore, PaymentGateway, Tenants, Ticker
from fastapi.testclient import TestClient


@pytest.fixture
def store() -> InvoiceStore:
    return InvoiceStore(Ticker())


@pytest.fixture
def client(store) -> TestClient:
    tenants = Tenants()
    client = TestClient(create_app(tenants, store, PaymentGateway()))
    client.headers["Authorization"] = f"Bearer {tenants.register('mobile')}"
    return client


def test_an_invoice_has_cents_a_due_day_and_an_issue_instant_in_utc(client, store):
    invoice = store.add("mobile", "Ada Ltd", 12_345, "EUR", date(2026, 6, 30))
    response = client.get(f"/invoices/{invoice.id}")
    assert response.status_code == 200
    assert response.json() == {
        "id": invoice.id,
        "customer": "Ada Ltd",
        "amountCents": 12345,
        "currency": "EUR",
        "status": "OPEN",
        "dueDate": "2026-06-30",
        "issuedAt": "2026-06-01T09:00:00Z",
    }


def test_an_invoice_is_created_with_an_amount_in_cents(client):
    body = {
        "customer": "Grace Ltd",
        "amountCents": 1990,
        "currency": "EUR",
        "dueDate": "2026-07-01",
    }
    response = client.post("/invoices", json=body)
    assert response.status_code == 201
    assert "Location" in response.headers
    assert response.json()["amountCents"] == 1990
    assert response.json()["dueDate"] == "2026-07-01"


def test_the_list_wraps_invoices_in_data(client, store):
    store.add("mobile", "Linus Ltd", 500, "EUR", date(2026, 8, 1))
    (invoice,) = client.get("/invoices").json()["data"]
    assert invoice["customer"] == "Linus Ltd"
    assert invoice["amountCents"] == 500
