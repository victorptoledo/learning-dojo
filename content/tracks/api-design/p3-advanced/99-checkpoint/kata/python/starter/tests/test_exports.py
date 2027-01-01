"""A few of the rules, to start from. They fail until the API follows the README."""

import pytest
from api import create_app
from fastapi.testclient import TestClient
from services import BackgroundJobs, Exporter, Partners, Ticker, WebhookSender


@pytest.fixture
def partners() -> Partners:
    return Partners()


@pytest.fixture
def client(partners) -> TestClient:
    ticker = Ticker()
    return TestClient(
        create_app(partners, Exporter(), BackgroundJobs(ticker), WebhookSender(), ticker)
    )


def test_an_export_runs_in_the_background(client, partners):
    acme = partners.register("acme-test", "exports:read", "exports:write")
    response = client.post(
        "/exports",
        json={"dataset": "orders", "format": "csv"},
        headers={"Authorization": f"Bearer {acme.api_key}"},
    )
    assert response.status_code == 202
    assert "Location" in response.headers
    assert response.json()["status"] == "RUNNING"


def test_no_key_is_401(client):
    response = client.get("/exports/exp_1")
    assert response.status_code == 401
    assert "WWW-Authenticate" in response.headers
