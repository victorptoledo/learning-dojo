import base64
import hmac
import json
from datetime import datetime, timedelta
from typing import Any

import pytest
from api import create_app
from fastapi.testclient import TestClient
from services import BackgroundJobs, Exporter, Partners, Ticker, WebhookSender

ORDERS = {"dataset": "orders", "format": "csv"}
INVOICES = {"dataset": "invoices", "format": "ndjson"}
MISSING = "/exports/exp_0"


class Service:
    def __init__(self):
        self.ticker = Ticker()
        self.jobs = BackgroundJobs(self.ticker)
        self.partners = Partners()
        self.exporter = Exporter()
        self.sender = WebhookSender()
        app = create_app(self.partners, self.exporter, self.jobs, self.sender, self.ticker)
        self.client = TestClient(app, raise_server_exceptions=False)

    def partner(self, id: str, *scopes: str) -> "PartnerClient":
        return PartnerClient(self, id, scopes or ("exports:read", "exports:write"))

    def after(self, **duration: int) -> None:
        self.ticker.advance(timedelta(**duration))
        self.jobs.run_due()


class PartnerClient:
    def __init__(self, service: Service, id: str, scopes: tuple[str, ...]):
        self.service = service
        self.id = id
        self.credentials = service.partners.register(id, *scopes)
        self.headers = {"Authorization": f"Bearer {self.credentials.api_key}"}

    def get(self, path: str):
        return self.service.client.get(path, headers=self.headers)

    def start(self, body=ORDERS):
        return self.service.client.post("/exports", json=body, headers=self.headers)

    def started(self, body=ORDERS) -> str:
        response = self.start(body)
        assert response.status_code == 202, response.text
        return response.json()["id"]

    @property
    def deliveries(self):
        return self.service.sender.deliveries_to(self.id)


@pytest.fixture
def service() -> Service:
    return Service()


@pytest.fixture
def acme(service) -> PartnerClient:
    return service.partner("acme-test")


def is_problem(response, status: int, kind: str):
    assert response.status_code == status, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")
    assert response.json()["type"] == f"https://api.dojo.example/problems/{kind}"
    assert response.json()["status"] == status
    return response


# Who is calling


def test_a_key_in_the_query_string_is_refused_even_a_valid_one(service, acme):
    path = f"/exports?apiKey={acme.credentials.api_key}"
    is_problem(service.client.post(path, json=ORDERS), 400, "key-in-query")
    is_problem(acme.get(f"/exports/exp_1?apiKey={acme.credentials.api_key}"), 400, "key-in-query")


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"Authorization": "Basic YWRtaW46YWRtaW4="},
        {"Authorization": "Bearer dk_test_not_a_key"},
    ],
)
def test_a_missing_malformed_or_unknown_key_is_401_with_a_bearer_challenge(service, headers):
    for response in (
        service.client.get("/exports/exp_1", headers=headers),
        service.client.post("/exports", json=ORDERS, headers=headers),
    ):
        is_problem(response, 401, "unauthorized")
        assert response.headers["WWW-Authenticate"] == 'Bearer error="invalid_token"'
        assert "RateLimit" not in response.headers


def test_a_key_without_the_scope_is_403_naming_the_scope(service):
    reader = service.partner("reader", "exports:read")
    challenge = is_problem(reader.start(), 403, "insufficient-scope").headers["WWW-Authenticate"]
    assert challenge == 'Bearer error="insufficient_scope", scope="exports:write"'
    writer = service.partner("writer", "exports:write")
    challenge = is_problem(writer.get("/exports/exp_1"), 403, "insufficient-scope").headers
    assert 'scope="exports:read"' in challenge["WWW-Authenticate"]


# Long-running operations


def test_an_export_is_accepted_at_once_and_runs_in_the_background(service, acme):
    accepted = acme.start()
    assert accepted.status_code == 202
    running = accepted.json()
    path = f"/exports/{running['id']}"
    assert running == {"id": running["id"], **ORDERS, "status": "RUNNING"}
    assert accepted.headers["Location"].endswith(path)
    assert accepted.headers["Retry-After"] == "5"
    assert service.exporter.runs == 0, "the export must not run inside the request"

    polled = acme.get(path)
    assert (polled.status_code, polled.json()) == (200, running)
    assert polled.headers["Retry-After"] == "5"

    service.jobs.run_due()
    assert service.exporter.runs == 1
    done = acme.get(path)
    url = f"https://files.dojo.example/exports/{running['id']}.csv"
    assert done.json() == {**running, "status": "SUCCEEDED", "resultUrl": url}
    assert "Retry-After" not in done.headers


def test_a_failed_export_says_why_as_a_problem(service, acme):
    export_id = acme.started(INVOICES)
    service.jobs.run_due()
    response = acme.get(f"/exports/{export_id}")
    assert response.status_code == 200
    assert response.json() == {
        "id": export_id,
        **INVOICES,
        "status": "FAILED",
        "error": {
            "type": "https://api.dojo.example/problems/export-failed",
            "title": "Export failed",
            "detail": "the invoices warehouse is offline",
        },
    }


@pytest.mark.parametrize(
    "body", [ORDERS | {"format": "xlsx"}, ORDERS | {"dataset": "users"}, {"dataset": "orders"}]
)
def test_an_invalid_request_is_a_400_problem_and_starts_nothing(service, acme, body):
    response = acme.start(body)
    assert response.status_code == 400
    assert response.headers["Content-Type"].startswith("application/problem+json")
    assert response.headers["RateLimit"] == '"default";r=9;t=1'
    service.jobs.run_due()
    assert service.exporter.runs == 0
    assert acme.deliveries == []


def test_another_partners_export_is_as_unknown_as_a_missing_one(service, acme):
    other = service.partner("other")
    path = f"/exports/{acme.started()}"
    for response in (other.get(path), other.get("/exports/exp_999999")):
        problem = is_problem(response, 404, "export-not-found").json()
        assert problem["title"] == "Export not found"
        assert "dataset" not in problem
    assert acme.get(path).status_code == 200


# Rate limiting


def budget(response) -> str:
    assert response.headers["RateLimit-Policy"] == '"default";q=10;w=10'
    return response.headers["RateLimit"]


def test_every_answer_tells_the_client_its_budget_and_a_burst_ends_in_429(service, acme):
    for used in range(1, 11):
        response = is_problem(acme.get(MISSING), 404, "export-not-found")
        assert budget(response) == f'"default";r={10 - used};t={used}'
    refused = is_problem(acme.get(MISSING), 429, "rate-limited")
    assert refused.headers["Retry-After"] == "1"
    assert budget(refused) == '"default";r=0;t=10'

    service.ticker.advance(timedelta(seconds=1))
    assert budget(is_problem(acme.get(MISSING), 404, "export-not-found")) == '"default";r=0;t=10'
    is_problem(acme.get(MISSING), 429, "rate-limited")

    service.ticker.advance(timedelta(milliseconds=3500))
    assert budget(acme.get(MISSING)) == '"default";r=2;t=8'


def test_the_retry_after_of_a_429_is_the_time_until_the_next_token(service, acme):
    for _ in range(10):
        acme.get(MISSING)
    service.ticker.advance(timedelta(milliseconds=200))
    assert is_problem(acme.get(MISSING), 429, "rate-limited").headers["Retry-After"] == "1"
    service.ticker.advance(timedelta(seconds=10))
    assert budget(acme.get(MISSING)) == '"default";r=9;t=1'


def test_each_partner_has_its_own_bucket_and_it_is_checked_before_the_scope(service):
    busy = service.partner("busy", "exports:read")
    for _ in range(10):
        busy.get(MISSING)
    is_problem(busy.get(MISSING), 429, "rate-limited")
    is_problem(busy.start(), 429, "rate-limited")
    fresh = service.partner("fresh", "exports:read")
    assert budget(is_problem(fresh.start(), 403, "insufficient-scope")) == '"default";r=9;t=1'
    assert budget(fresh.get(MISSING)) == '"default";r=8;t=2'


# Webhooks


def event_of(partner: PartnerClient, delivery) -> dict[str, Any]:
    """The event of a delivery, after checking its headers and its signature."""
    headers = {name.lower(): value for name, value in delivery.headers.items()}
    event = json.loads(delivery.body)
    assert headers["content-type"].startswith("application/json")
    assert headers["webhook-id"] == event["id"] != ""
    key = base64.b64decode(partner.credentials.webhook_secret.removeprefix("whsec_"))
    content = f"{headers['webhook-id']}.{headers['webhook-timestamp']}.{delivery.body}"
    signature = base64.b64encode(hmac.digest(key, content.encode(), "sha256")).decode()
    assert headers["webhook-signature"] == f"v1,{signature}"
    return event


def sent_at(delivery) -> str:
    headers = {name.lower(): value for name, value in delivery.headers.items()}
    return headers["webhook-timestamp"]


def test_a_finished_export_is_announced_by_a_signed_webhook(service, acme):
    export_id = acme.started()
    assert acme.deliveries == [], "nothing is sent before the export finishes"
    service.after(seconds=90)
    (delivery,) = acme.deliveries
    event = event_of(acme, delivery)
    assert sent_at(delivery) == str(int(service.ticker.now.timestamp()))
    assert event["type"] == "export.succeeded"
    assert event["createdAt"].endswith("Z")
    assert datetime.fromisoformat(event["createdAt"]) == service.ticker.now
    url = f"https://files.dojo.example/exports/{export_id}.csv"
    assert event["data"] == {"exportId": export_id, "status": "SUCCEEDED", "resultUrl": url}


def test_a_failed_export_is_announced_too(service, acme):
    export_id = acme.started(INVOICES)
    service.jobs.run_due()
    (delivery,) = acme.deliveries
    event = event_of(acme, delivery)
    assert event["type"] == "export.failed"
    assert event["data"]["exportId"] == export_id
    assert event["data"]["status"] == "FAILED"


def test_every_event_has_its_own_id(service, acme):
    acme.started()
    acme.started({"dataset": "customers", "format": "ndjson"})
    service.jobs.run_due()
    first, second = (event_of(acme, delivery) for delivery in acme.deliveries)
    assert first["id"] != second["id"]


def test_a_failed_delivery_is_retried_after_10_then_20_seconds_with_the_same_id(service, acme):
    service.sender.fail_next(acme.id, 2)
    acme.started()
    start = int(service.ticker.now.timestamp())
    service.jobs.run_due()
    for wait, deliveries in ((9, 1), (1, 2), (19, 2), (1, 3), (3600, 3)):
        service.after(seconds=wait)
        assert len(acme.deliveries) == deliveries
    events = [event_of(acme, delivery) for delivery in acme.deliveries]
    assert events[0] == events[1] == events[2]
    assert [sent_at(delivery) for delivery in acme.deliveries] == [
        str(start + offset) for offset in (0, 10, 30)
    ]


def test_delivery_gives_up_after_five_attempts(service, acme):
    service.sender.fail_next(acme.id, 1000)
    acme.started()
    service.jobs.run_due()
    for attempts, wait in enumerate((10, 20, 40, 80), start=2):
        service.after(seconds=wait)
        assert len(acme.deliveries) == attempts
    service.after(hours=6)
    assert len(acme.deliveries) == 5
