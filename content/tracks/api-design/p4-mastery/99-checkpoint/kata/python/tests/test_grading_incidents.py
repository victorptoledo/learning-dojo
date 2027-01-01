import ast
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import pytest
from api import create_app
from billing import InvoiceStore, PaymentGateway, Tenants, Ticker
from fastapi.testclient import TestClient

NEW_INVOICE = {
    "customer": "Ada Ltd",
    "amountCents": 1990,
    "currency": "EUR",
    "dueDate": "2026-12-31",
}


class Billing:
    def __init__(self):
        self.ticker = Ticker()
        self.tenants = Tenants()
        self.store = InvoiceStore(self.ticker)
        self.gateway = PaymentGateway()
        app = create_app(self.tenants, self.store, self.gateway)
        self.client = TestClient(app, raise_server_exceptions=False)

    def tenant(self, id: str) -> Tenant:
        return Tenant(self, id)


class Tenant:
    def __init__(self, billing: Billing, id: str):
        self.billing = billing
        self.id = id
        self.headers = {"Authorization": f"Bearer {billing.tenants.register(id)}"}

    def invoice(self, cents: int = 1000) -> int:
        due = date(2026, 9, 30)
        return self.billing.store.add(self.id, f"Customer of {self.id}", cents, "EUR", due).id

    def get(self, path: str):
        return self.billing.client.get(path, headers=self.headers)

    def create(self, **changes):
        body = {k: v for k, v in (NEW_INVOICE | changes).items() if v is not None}
        return self.billing.client.post("/invoices", json=body, headers=self.headers)

    def pay(self, invoice_id: int, cents: int = 1000, key: str | None = "key-1"):
        headers = self.headers | ({} if key is None else {"Idempotency-Key": key})
        path = f"/invoices/{invoice_id}/payments"
        return self.billing.client.post(path, json={"amountCents": cents}, headers=headers)


@pytest.fixture
def billing() -> Billing:
    return Billing()


@pytest.fixture
def acme(billing) -> Tenant:
    return billing.tenant("acme")


def is_problem(response, status: int, kind: str):
    assert response.status_code == status, response.text
    assert response.headers["Content-Type"].startswith("application/problem+json")
    assert response.json()["type"] == f"https://api.dojo.example/problems/{kind}"
    assert response.json()["status"] == status
    return response


# INC-1: the accidental breaking change, and money and time


def test_inc1_an_invoice_is_back_in_the_v1_shape(billing, acme):
    billing.ticker.advance(timedelta(days=200, minutes=5))  # winter time in Lisbon
    invoice_id = acme.invoice(12_345)
    assert acme.get(f"/invoices/{invoice_id}").json() == {
        "id": invoice_id,
        "customer": "Customer of acme",
        "amountCents": 12345,
        "currency": "EUR",
        "status": "OPEN",
        "dueDate": "2026-09-30",
        "issuedAt": "2026-12-18T09:05:00Z",
    }


@pytest.mark.parametrize("cents", [1, 29, 1005, 99_999_999_999])
def test_inc1_amounts_in_cents_survive_without_rounding(billing, acme, cents):
    created = acme.create(amountCents=cents)
    assert created.status_code == 201
    invoice = created.json()
    assert created.headers["Location"].endswith(f"/invoices/{invoice['id']}")
    assert (invoice["amountCents"], invoice["dueDate"]) == (cents, "2026-12-31")
    assert billing.store.find(invoice["id"]).amount_cents == cents


@pytest.mark.parametrize(
    "changes",
    [
        {"amountCents": None, "amount": 12.3},
        {"amountCents": 12.5},
        {"amountCents": 0},
        {"customer": " "},
        {"currency": "euro"},
        {"dueDate": None},
        {"dueDate": "2026-02-30"},
    ],
)
def test_inc1_an_invalid_invoice_is_a_400_problem(acme, changes):
    response = acme.create(**changes)
    assert response.status_code == 400
    assert response.headers["Content-Type"].startswith("application/problem+json")


def test_inc1_the_sources_use_exact_types():
    found = []
    for path in sorted(Path(__file__).parent.parent.glob("*.py")):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Name) and node.id == "float":
                found.append(f"{path.name}:{node.lineno}: float")
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
                found.append(f"{path.name}:{node.lineno}: /")
    assert found == [], "money is an int of cents, never a float"


# INC-2: the unbounded list


def test_inc2_the_list_has_a_default_page_size_and_a_next_link(acme):
    ids = [acme.invoice() for _ in range(120)]
    first = acme.get("/invoices")
    assert [invoice["id"] for invoice in first.json()["data"]] == ids[:50]
    cursor = first.json()["nextCursor"]
    assert isinstance(cursor, str)
    assert not cursor.isdigit(), "the cursor is opaque, not a plain id or offset"
    assert first.links["next"]["url"].endswith(f"cursor={cursor}")
    second = acme.get(first.links["next"]["url"])
    assert [invoice["id"] for invoice in second.json()["data"]] == ids[50:100]
    everything = acme.get("/invoices?limit=200")
    assert len(everything.json()["data"]) == 120
    assert everything.json()["nextCursor"] is None
    assert "Link" not in everything.headers


def test_inc2_the_page_size_is_bounded(acme):
    for limit in (0, 201, 100_000, -5):
        is_problem(acme.get(f"/invoices?limit={limit}"), 400, "invalid-parameter")
    assert acme.get("/invoices?limit=1").status_code == 200


def test_inc2_cursors_walk_every_invoice_once_while_new_ones_arrive(acme):
    expected = [acme.invoice() for _ in range(95)]
    seen = []
    path = "/invoices?limit=40"
    for _ in range(20):
        page = acme.get(path).json()
        seen += [invoice["id"] for invoice in page["data"]]
        if page["nextCursor"] is None:
            break
        path = f"/invoices?limit=40&cursor={page['nextCursor']}"
        expected += [acme.invoice() for _ in range(3)]
    assert seen == expected


@pytest.mark.parametrize("cursor", ["not-a-cursor", "42", "djE6LTU", "%C3%A9"])
def test_inc2_a_cursor_from_somewhere_else_is_refused(acme, cursor):
    is_problem(acme.get(f"/invoices?cursor={cursor}"), 400, "invalid-cursor")


# INC-3: the leaky 500


def test_inc3_an_unexpected_error_is_a_500_problem_that_reveals_nothing(billing, acme):
    billing.gateway.break_next = True
    response = is_problem(acme.pay(acme.invoice()), 500, "internal-error")
    for secret in ("postgresql", "10.0.3.7", "billing_rw", "RuntimeError", "Traceback", ".py"):
        assert secret not in response.text
    assert response.json()["instance"], "an id that support can find in the logs"


# INC-4: broken object-level authorisation


def test_inc4_a_tenant_sees_and_pays_only_its_own_invoices(billing, acme):
    other = billing.tenant("other")
    invoice_id = acme.invoice(4200)
    foreign = is_problem(other.get(f"/invoices/{invoice_id}"), 404, "invoice-not-found")
    missing = is_problem(other.get("/invoices/999999999"), 404, "invoice-not-found")
    assert foreign.json()["title"] == missing.json()["title"] == "Invoice not found"
    assert "acme" not in foreign.text
    is_problem(other.pay(invoice_id, 4200), 404, "invoice-not-found")
    assert billing.gateway.charges == 0
    assert acme.get(f"/invoices/{invoice_id}").json()["status"] == "OPEN"
    assert other.get("/invoices").json()["data"] == []


# INC-5: duplicate charges


def test_inc5_a_payment_needs_an_idempotency_key(billing, acme):
    invoice_id = acme.invoice()
    is_problem(acme.pay(invoice_id, key=None), 400, "idempotency-key-missing")
    is_problem(acme.pay(invoice_id, key=" "), 400, "idempotency-key-missing")
    assert billing.gateway.charges == 0


def test_inc5_a_retry_with_the_same_key_replays_the_payment(billing, acme):
    invoice_id = acme.invoice(2500)
    first = acme.pay(invoice_id, 2500)
    assert first.status_code == 201
    assert "Location" in first.headers
    assert "Idempotent-Replayed" not in first.headers
    payment = first.json()
    assert payment["id"]
    assert payment == {
        "id": payment["id"],
        "invoiceId": invoice_id,
        "amountCents": 2500,
        "currency": "EUR",
        "chargeId": "ch_1",
    }
    again = acme.pay(invoice_id, 2500)
    assert (again.status_code, again.json()) == (201, payment)
    assert again.headers["Idempotent-Replayed"] == "true"
    assert billing.gateway.charges == 1
    assert acme.get(f"/invoices/{invoice_id}").json()["status"] == "PAID"


def test_inc5_a_paid_invoice_is_not_charged_again_and_keys_are_not_reused(billing, acme):
    invoice_id, another = acme.invoice(3000), acme.invoice(3000)
    assert acme.pay(invoice_id, 3000, "used").status_code == 201
    is_problem(acme.pay(invoice_id, 3000, "new-1"), 409, "invoice-already-paid")
    is_problem(acme.pay(another, 3000, "used"), 422, "idempotency-key-reused")
    is_problem(acme.pay(invoice_id, 2999, "used"), 422, "idempotency-key-reused")
    is_problem(acme.pay(another, 2999, "new-2"), 422, "amount-mismatch")
    assert billing.gateway.charges == 1


def test_inc5_keys_belong_to_one_tenant(billing, acme):
    other = billing.tenant("other")
    assert acme.pay(acme.invoice()).status_code == 201
    theirs = other.pay(other.invoice())
    assert theirs.status_code == 201
    assert "Idempotent-Replayed" not in theirs.headers
    assert billing.gateway.charges == 2


@pytest.mark.parametrize(
    ("keys", "statuses"), [(["same"] * 4, [201] * 4), (["one", "two"], [201, 409])]
)
def test_inc5_overlapping_requests_charge_an_invoice_once(billing, acme, keys, statuses):
    invoice_id = acme.invoice()
    with ThreadPoolExecutor(len(keys)) as pool:
        answers = list(pool.map(lambda key: acme.pay(invoice_id, key=key), keys))
    assert sorted(answer.status_code for answer in answers) == statuses
    assert billing.gateway.charges == 1


# INC-6: the retry storm


def test_inc6_an_outage_is_a_503_with_retry_after_and_the_key_stays_usable(billing, acme):
    invoice_id = acme.invoice()
    billing.gateway.fail_next = True
    down = is_problem(acme.pay(invoice_id), 503, "payment-provider-unavailable")
    assert down.headers["Retry-After"] == "30"
    assert acme.get(f"/invoices/{invoice_id}").json()["status"] == "OPEN"
    retry = acme.pay(invoice_id)
    assert retry.status_code == 201
    assert "Idempotent-Replayed" not in retry.headers
    assert billing.gateway.charges == 1


def test_inc6_after_a_500_the_key_stays_usable_too(billing, acme):
    invoice_id = acme.invoice()
    billing.gateway.break_next = True
    assert acme.pay(invoice_id).status_code == 500
    assert acme.pay(invoice_id).status_code == 201


# Nothing else broke


def test_authentication_still_works(billing):
    response = is_problem(billing.client.get("/invoices"), 401, "unauthorized")
    assert response.headers["WWW-Authenticate"].startswith("Bearer")
