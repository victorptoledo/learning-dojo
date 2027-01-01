"""The billing domain: tenants, invoices, the card processor and the clock. Written for you."""

import hashlib
import itertools
import secrets
import threading
import time
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

OPEN = "OPEN"
PAID = "PAID"


class Ticker:
    """The current time, which the tests can move forward."""

    def __init__(self) -> None:
        self.now = datetime(2026, 6, 1, 9, tzinfo=UTC)

    def advance(self, duration: timedelta) -> None:
        self.now += duration


@dataclass(frozen=True)
class Invoice:
    """Money in minor units (cents) with its currency, a due date (a calendar day, no time) and the
    instant it was issued."""

    id: int
    tenant: str
    customer: str
    amount_cents: int
    currency: str
    due_date: date
    issued_at: datetime
    status: str = OPEN


class InvoiceStore:
    """The invoices of every tenant, ordered by id. Ids grow, so new invoices always come after the
    ones that exist. The seeded tenant northwind has 5,000 invoices."""

    def __init__(self, ticker: Ticker) -> None:
        self._ticker = ticker
        self._invoices: dict[int, Invoice] = {}
        self._lock = threading.Lock()
        for i in range(1, 5001):
            self.add("northwind", f"Customer {i}", 1000 + i, "EUR", date(2026, 6, 30))
        self.add("contoso", "Fabrikam", 99_00, "USD", date(2026, 7, 15))

    def add(
        self, tenant: str, customer: str, amount_cents: int, currency: str, due_date: date
    ) -> Invoice:
        """Stores a new open invoice issued now."""
        with self._lock:
            id = len(self._invoices) + 1
            invoice = Invoice(
                id, tenant, customer, amount_cents, currency, due_date, self._ticker.now
            )
            self._invoices[id] = invoice
            return invoice

    def find(self, invoice_id: int) -> Invoice | None:
        """Any tenant's invoice with this id."""
        return self._invoices.get(invoice_id)

    def of_tenant(self, tenant: str) -> list[Invoice]:
        """Every invoice of the tenant, by id."""
        with self._lock:
            return [invoice for invoice in self._invoices.values() if invoice.tenant == tenant]

    def of_tenant_after(self, tenant: str, after_id: int, limit: int) -> list[Invoice]:
        """At most `limit` invoices of the tenant whose id is greater than `after_id`, by id."""
        with self._lock:
            later = (self._invoices[id] for id in range(after_id + 1, len(self._invoices) + 1))
            return list(itertools.islice((i for i in later if i.tenant == tenant), limit))

    def save(self, invoice: Invoice) -> None:
        with self._lock:
            self._invoices[invoice.id] = invoice


class GatewayUnavailable(Exception):
    def __init__(self) -> None:
        super().__init__("the card processor did not answer within 10 s")


class PaymentGateway:
    """The card processor: slow, and every charge moves money, so the tests count them. They can
    make the next call fail, and then nothing is charged."""

    def __init__(self) -> None:
        self.charges = 0
        self.fail_next = False
        """The next charge fails with GatewayUnavailable, as if the provider were down."""
        self.break_next = False
        """The next charge fails with a RuntimeError, as if our own payments database had a bug."""
        self._lock = threading.Lock()

    def charge(self, tenant: str, invoice_id: int, amount_cents: int) -> str:
        """Charges the amount and returns the charge id."""
        time.sleep(0.02)
        with self._lock:
            if self.fail_next:
                self.fail_next = False
                raise GatewayUnavailable
            if self.break_next:
                self.break_next = False
                address = "postgresql://10.0.3.7:5432/payments user=billing_rw"
                raise RuntimeError(f"connection pool exhausted: {address} (invoice {invoice_id})")
            self.charges += 1
            return f"ch_{self.charges}"


class Tenants:
    """The companies that bill their customers through this API, and their API keys, stored as
    SHA-256 hashes. Two are seeded for trying the API by hand; the tests register their own."""

    def __init__(self) -> None:
        self._tenant_by_key_hash = {
            _hash("bk_test_northwind_try_me"): "northwind",
            _hash("bk_test_contoso_try_me"): "contoso",
        }

    def register(self, tenant: str) -> str:
        """Registers a tenant and returns its new API key."""
        key = f"bk_test_{secrets.token_hex(16)}"
        self._tenant_by_key_hash[_hash(key)] = tenant
        return key

    def authenticate(self, key: str) -> str | None:
        """The tenant this key belongs to, or None for an unknown key."""
        return self._tenant_by_key_hash.get(_hash(key))


def _hash(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()
