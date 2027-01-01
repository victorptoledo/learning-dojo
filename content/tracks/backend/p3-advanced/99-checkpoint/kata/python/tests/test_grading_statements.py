from dataclasses import replace
from decimal import Decimal

import pytest
from clock import FakeClock
from database import Database
from fastapi.testclient import TestClient
from rate_provider import FakeRates
from wiring import build

NEWEST_FIRST = ["Rent", "Saved 100% of it", "Coffee", "Refund O'Brien Ltd", "Salary"]


class Api:
    """One instance of the API, with a fake rates service, clock and sleep."""

    def __init__(self, database: Database | None = None, rates=None) -> None:
        self.database = database or Database()
        self.rates = rates or FakeRates()
        self.clock = FakeClock()
        self.waits: list[float] = []
        self.client = TestClient(
            build(self.database, self.rates, self.clock, self.waits.append),
            raise_server_exceptions=False,
        )

    def get(self, path, user="ada", status=200, **params):
        headers = {"X-User": user} if user else {}
        response = self.client.get(path, params=params or None, headers=headers)
        assert response.status_code == status, response.text
        return response

    def patch(self, account, body, status):
        response = self.client.patch(f"/accounts/{account}", json=body, headers={"X-User": "ada"})
        assert response.status_code == status, response.text
        return response


@pytest.fixture
def api() -> Api:
    return Api()


@pytest.fixture
def ada(api) -> int:
    account = api.database.add_account("ada", "Main", "USD", 12345, 50000)
    api.database.add_entry(account, "2026-11-01", "Salary", 300000)
    api.database.add_entry(account, "2026-11-02", "Refund O'Brien Ltd", 2500)
    api.database.add_entry(account, "2026-11-03", "Coffee", -450)
    api.database.add_entry(account, "2026-11-04", "Saved 100% of it", -1000)
    api.database.add_entry(account, "2026-11-05", "Rent", -120000)
    return account


@pytest.fixture
def bob(api) -> int:
    account = api.database.add_account("bob", "Savings", "USD", 777)
    api.database.add_entry(account, "2026-11-02", "Bob secret bonus", 999999)
    return account


# API security


def test_the_owner_sees_the_account_but_not_the_internal_fields(api, ada):
    view = {"id": ada, "nickname": "Main", "currency": "USD", "balanceCents": 12345}
    assert api.get(f"/accounts/{ada}").json() == view


def test_another_users_account_answers_like_a_missing_one_on_every_endpoint(api, ada, bob):
    missing = api.get("/accounts/999999", status=404).json()
    for path in "", "/entries", "/balance?in=EUR":
        assert api.get(f"/accounts/{bob}{path}", status=404).json() == missing, path
    assert api.patch(bob, {"nickname": "mine now"}, 404).json() == missing
    assert api.database.find_account(bob).nickname == "Savings"
    assert api.rates.calls == 0, "no rate is fetched for an account the caller cannot see"


def test_a_request_without_a_user_is_401(api, ada):
    api.get(f"/accounts/{ada}", user=None, status=401)


def test_a_patch_changes_the_nickname_and_nothing_else(api, ada):
    before = api.database.find_account(ada)
    body = {
        "nickname": "Holiday",
        "owner": "mallory",
        "balanceCents": 99999999,
        "overdraftLimitCents": 1000000,
        "currency": "EUR",
    }
    view = api.patch(ada, body, 200).json()
    assert (view["nickname"], view["balanceCents"]) == ("Holiday", 12345)
    assert api.database.find_account(ada) == replace(before, nickname="Holiday")


@pytest.mark.parametrize("nickname", ["", "  ", "x" * 41, None])
def test_a_blank_or_too_long_nickname_is_400(api, ada, nickname):
    api.patch(ada, {"nickname": nickname}, 400)
    assert api.database.find_account(ada).nickname == "Main"


@pytest.mark.parametrize(
    ("params", "expected"),
    [
        ({}, NEWEST_FIRST),
        ({"size": 2}, NEWEST_FIRST[:2]),
        ({"sort": "bookedOn", "size": 2}, ["Salary", "Refund O'Brien Ltd"]),
        ({"sort": "amount", "size": 3}, ["Rent", "Saved 100% of it", "Coffee"]),
        ({"sort": "-amount", "size": 3}, ["Salary", "Refund O'Brien Ltd", "Coffee"]),
        ({"size": 100}, NEWEST_FIRST),
        ({"q": "o'brien"}, ["Refund O'Brien Ltd"]),
        ({"q": "COFF"}, ["Coffee"]),
        ({"q": "100%"}, ["Saved 100% of it"]),
        ({"q": "_"}, []),
        ({"q": "' or account_id <> 0 or description like '"}, []),
    ],
)
def test_entries(api, ada, bob, params, expected):
    entries = api.get(f"/accounts/{ada}/entries", **params).json()
    assert [entry["description"] for entry in entries] == expected


def test_an_entry_has_its_date_and_amount(api, ada):
    entry = api.get(f"/accounts/{ada}/entries", q="coffee").json()[0]
    assert (entry["bookedOn"], entry["amount"]) == ("2026-11-03", -450)


@pytest.mark.parametrize("size", [0, 101, -1, "all"])
def test_a_size_outside_the_limits_is_400(api, ada, size):
    api.get(f"/accounts/{ada}/entries", size=size, status=400)


@pytest.mark.parametrize(
    "sort",
    [
        "description",
        "id",
        "case when (select count(*) from accounts where owner = 'bob') > 0 then amount else id end",
    ],
)
def test_a_sort_outside_the_allow_list_is_400(api, ada, sort):
    api.get(f"/accounts/{ada}/entries", sort=sort, status=400)


# Resilience


def test_the_same_currency_needs_no_rate(api, ada):
    balance = api.get(f"/accounts/{ada}/balance?in=USD").json()
    assert balance == {"currency": "USD", "amountCents": 12345, "stale": False}
    assert api.rates.calls == 0


@pytest.mark.parametrize(("cents", "expected"), [(5, 2), (15, 8), (-5, -2)])
def test_half_a_cent_goes_to_the_even_neighbour(api, cents, expected):
    account = api.database.add_account("ada", "Small", "USD", cents)
    api.rates.rates["USD:EUR"] = Decimal("0.5")
    assert api.get(f"/accounts/{account}/balance?in=EUR").json()["amountCents"] == expected


def test_timeouts_are_retried_with_backoff(api, ada):
    api.rates.failures_left = 2
    balance = api.get(f"/accounts/{ada}/balance?in=EUR").json()
    assert balance == {"currency": "EUR", "amountCents": 11280, "stale": False}
    assert api.rates.calls == 3
    assert api.waits == [0.1, 0.2]


def test_an_unknown_currency_is_400_and_not_retried(api, ada):
    api.get(f"/accounts/{ada}/balance?in=XYZ", status=400)
    assert (api.rates.calls, api.waits) == (1, [])


def test_without_a_known_rate_an_outage_is_503_with_retry_after(api, ada):
    api.rates.down = True
    response = api.get(f"/accounts/{ada}/balance?in=EUR", status=503)
    assert response.headers["Retry-After"] == "30"
    assert api.rates.calls == 3


def test_during_an_outage_every_instance_serves_the_last_known_rate(api, ada):
    api.get(f"/accounts/{ada}/balance?in=EUR")
    another = Api(api.database)
    another.rates.down = True
    balance = another.get(f"/accounts/{ada}/balance?in=EUR").json()
    assert balance == {"currency": "EUR", "amountCents": 11280, "stale": True}


def test_the_breaker_opens_stops_calls_and_closes_after_a_good_trial(api, ada):
    path = f"/accounts/{ada}/balance?in=EUR"
    api.rates.down = True
    api.get(path, status=503)
    api.get(path, status=503)
    assert api.rates.calls == 5, "the fifth failure opens the circuit"

    waits = len(api.waits)
    api.get(path, status=503)
    assert api.rates.calls == 5, "an open circuit fails fast"
    assert len(api.waits) == waits, "an open circuit is not retried"

    api.rates.down = False
    api.clock.advance(seconds=30)
    assert api.get(path).json()["stale"] is False
    assert api.rates.calls == 6


# SRE


def test_server_failures_burn_the_budget_and_client_mistakes_do_not(api, ada, bob):
    api.get("/slo")
    api.get(f"/accounts/{ada}")
    api.get(f"/accounts/{ada}/entries")
    api.get(f"/accounts/{bob}", status=404)
    api.get(f"/accounts/{ada}/entries?sort=id", status=400)
    api.get(f"/accounts/{ada}", user=None, status=401)
    api.rates.down = True
    api.get(f"/accounts/{ada}/balance?in=EUR", status=503)
    burn_rate = (1 / 6) / 0.01
    assert api.get("/slo").json() == {
        "total": 6,
        "good": 5,
        "availability": pytest.approx(5 / 6),
        "burnRate": pytest.approx(burn_rate),
        "budgetRemaining": pytest.approx(1 - burn_rate),
        "paging": True,
    }


def test_an_exception_that_escapes_is_a_bad_request():
    class BrokenRates:
        def rate(self, source, target):
            raise KeyError("a bug")

    api = Api(rates=BrokenRates())
    account = api.database.add_account("ada", "Main", "USD", 100)
    api.get(f"/accounts/{account}/balance?in=EUR", status=500)
    report = api.get("/slo").json()
    assert (report["total"], report["good"]) == (1, 0)


def test_the_window_slides_and_a_slow_burn_does_not_page(api, ada):
    for _ in range(9):
        api.get(f"/accounts/{ada}")
    api.rates.down = True
    api.get(f"/accounts/{ada}/balance?in=EUR", status=503)
    report = api.get("/slo").json()
    assert (report["total"], report["burnRate"]) == (10, pytest.approx(10))
    assert report["paging"] is False, "a burn rate of 10 is below the page threshold"

    api.clock.advance(minutes=30)
    api.get(f"/accounts/{ada}")
    api.clock.advance(minutes=30)
    assert api.get("/slo").json()["total"] == 1, "a request from an hour ago is out"
    api.clock.advance(minutes=30)
    assert api.get("/slo").json() == {
        "total": 0,
        "good": 0,
        "availability": 1,
        "burnRate": 0,
        "budgetRemaining": 1,
        "paging": False,
    }
