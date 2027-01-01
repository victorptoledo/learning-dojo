"""What the exports API works with: the clock, background jobs, partners, the exporter and the
webhook client. Written for you."""

import base64
import hashlib
import heapq
import itertools
import secrets
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


class Ticker:
    """The current time, which the tests can move forward."""

    def __init__(self) -> None:
        self.now = datetime(2026, 6, 1, 9, tzinfo=UTC)

    def advance(self, duration: timedelta) -> None:
        self.now += duration


class BackgroundJobs:
    """Work that happens after the request has been answered. In a real service a worker pool would
    pick jobs up; here the tests call run_due() to let the background work run, and move the ticker
    forward to make delayed jobs due."""

    def __init__(self, ticker: Ticker) -> None:
        self._ticker = ticker
        self._jobs: list[tuple[datetime, int, Callable[[], None]]] = []
        self._order = itertools.count()

    def submit(self, task: Callable[[], None]) -> None:
        """Runs the task as soon as the workers get to it."""
        self.schedule(timedelta(), task)

    def schedule(self, delay: timedelta, task: Callable[[], None]) -> None:
        """Runs the task once this much time has passed on the ticker."""
        heapq.heappush(self._jobs, (self._ticker.now + delay, next(self._order), task))

    def run_due(self) -> int:
        """Runs every job that is due, earliest first, including the jobs they schedule that are
        already due, and returns how many ran."""
        ran = 0
        while self._jobs and self._jobs[0][0] <= self._ticker.now:
            _, _, task = heapq.heappop(self._jobs)
            task()
            ran += 1
        return ran


class ExportFailed(Exception):
    pass


class Exporter:
    """Builds the export file. In production it takes minutes, which is why it must not run inside a
    request; the tests count how often it runs. The invoices warehouse is offline, so every invoices
    export fails."""

    def __init__(self) -> None:
        self.runs = 0

    def run(self, export_id: str, dataset: str, format: str) -> str:
        """Builds the file for this export and returns where it can be downloaded."""
        self.runs += 1
        if dataset == "invoices":
            raise ExportFailed("the invoices warehouse is offline")
        return f"https://files.dojo.example/exports/{export_id}.{format}"


@dataclass(frozen=True)
class Partner:
    """A partner, the scopes its key grants and the secret its webhooks are signed with."""

    id: str
    scopes: frozenset[str]
    webhook_secret: str


@dataclass(frozen=True)
class Credentials:
    """What a partner is given once, when it registers."""

    api_key: str
    webhook_secret: str


class Partners:
    """The partners and their API keys. Only a SHA-256 hash of each key is kept, as a key store
    should. Two partners are seeded for trying the API by hand; the tests register their own."""

    def __init__(self) -> None:
        self._by_key_hash: dict[str, Partner] = {}
        read, write = "exports:read", "exports:write"
        self._add("dk_test_acme_try_me_with_curl", "acme", {read, write}, b"acme webhook secret!")
        self._add("dk_test_globex_read_only_key", "globex", {read}, b"globex webhook secret")

    def register(self, partner_id: str, *scopes: str) -> Credentials:
        """Registers a partner with these scopes and returns its new key and webhook secret."""
        api_key = f"dk_test_{secrets.token_hex(16)}"
        partner = self._add(api_key, partner_id, set(scopes), secrets.token_bytes(24))
        return Credentials(api_key, partner.webhook_secret)

    def authenticate(self, api_key: str) -> Partner | None:
        """The partner this key belongs to, or None for an unknown key."""
        return self._by_key_hash.get(_hash(api_key))

    def _add(self, api_key: str, partner_id: str, scopes: set[str], secret: bytes) -> Partner:
        webhook_secret = f"whsec_{base64.b64encode(secret).decode()}"
        partner = Partner(partner_id, frozenset(scopes), webhook_secret)
        self._by_key_hash[_hash(api_key)] = partner
        return partner


def _hash(api_key: str) -> str:
    return hashlib.sha256(api_key.encode()).hexdigest()


@dataclass(frozen=True)
class Delivery:
    """One attempt to deliver a webhook, and the status the partner's endpoint answered."""

    partner_id: str
    headers: Mapping[str, str]
    body: str
    status: int


class WebhookSender:
    """The outbound HTTP client that POSTs webhooks to each partner's registered endpoint. A fake:
    it records every delivery, and the tests can make an endpoint answer 503 for a while."""

    def __init__(self) -> None:
        self._deliveries: list[Delivery] = []
        self._failures: Counter[str] = Counter()

    def deliver(self, partner_id: str, headers: Mapping[str, str], body: str) -> int:
        """POSTs the body with these headers to the partner's endpoint and returns its status."""
        status = 204
        if self._failures[partner_id] > 0:
            self._failures[partner_id] -= 1
            status = 503
        self._deliveries.append(Delivery(partner_id, dict(headers), body, status))
        return status

    def fail_next(self, partner_id: str, times: int) -> None:
        """Makes the partner's endpoint answer 503 to its next deliveries."""
        self._failures[partner_id] = times

    def deliveries_to(self, partner_id: str) -> list[Delivery]:
        """Every delivery attempt to this partner, in order."""
        return [delivery for delivery in self._deliveries if delivery.partner_id == partner_id]
