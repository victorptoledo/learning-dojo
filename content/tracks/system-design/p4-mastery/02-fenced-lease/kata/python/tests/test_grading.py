import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from fake_clock import FakeClock
from fenced_store import FencedStore
from lease import Lease, StaleTokenError
from lease_manager import LeaseManager


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


@pytest.fixture
def leases(clock: FakeClock) -> LeaseManager:
    return LeaseManager(timedelta(seconds=10), clock)


def acquire(leases: LeaseManager, owner: str) -> Lease:
    lease = leases.try_acquire(owner)
    assert lease is not None, f"{owner} should get the lease"
    return lease


def test_a_lease_blocks_everyone_until_it_expires(leases, clock):
    a = acquire(leases, "a")
    assert a == Lease("a", 1, clock() + timedelta(seconds=10))
    assert leases.try_acquire("a") is None, "even the holder must renew, not acquire"
    clock.advance(milliseconds=9999)
    assert leases.try_acquire("b") is None
    assert leases.current() == a
    clock.advance(milliseconds=1)
    assert leases.current() is None, "expired at exactly expires_at"
    assert acquire(leases, "b").token == 2


def test_renewing_extends_the_lease_and_keeps_the_token(leases, clock):
    a = acquire(leases, "a")
    clock.advance(seconds=6)
    assert leases.renew(a) == Lease("a", 1, clock() + timedelta(seconds=10))
    clock.advance(seconds=6)
    assert leases.try_acquire("b") is None, "the renewal is still live"
    assert leases.renew(a) is not None, "the earlier copy of the same lease can renew it"


def test_an_expired_or_superseded_lease_cannot_be_renewed(leases, clock):
    a = acquire(leases, "a")
    clock.advance(seconds=10)
    assert leases.renew(a) is None, "too late"
    b = acquire(leases, "b")
    assert leases.renew(a) is None, "a's token is no longer the live one"
    assert leases.renew(b) is not None


def test_releasing_lets_the_next_owner_in_with_a_higher_token(leases):
    a = acquire(leases, "a")
    assert leases.release(a) is True
    assert leases.release(a) is False, "already released"
    b = acquire(leases, "b")
    assert b.token == 2
    assert leases.release(a) is False, "a stale lease cannot release the live one"
    assert leases.current() == b
    assert leases.renew(a) is None


def test_tokens_strictly_increase_across_every_handover(leases, clock):
    tokens = []
    for i in range(20):
        lease = acquire(leases, f"w{i}")
        tokens.append(lease.token)
        if i % 2 == 0:
            leases.release(lease)
        else:
            clock.advance(seconds=11)
    assert tokens == list(range(1, 21))


def test_the_store_rejects_a_holder_that_woke_up_after_losing_its_lease(leases, clock):
    store = FencedStore()
    a = acquire(leases, "a")
    store.write("report", "A started", a.token)
    clock.advance(seconds=15)
    b = acquire(leases, "b")
    store.write("report", "B", b.token)
    with pytest.raises(StaleTokenError):
        store.write("report", "A", a.token)
    assert store.read("report") == "B"
    assert store.highest_token() == 2


def test_the_holder_may_write_many_times_and_newer_tokens_always_pass():
    store = FencedStore()
    assert store.highest_token() == 0
    store.write("k", "1", 5)
    store.write("k", "2", 5)
    store.write("other", "x", 7)
    assert store.read("k") == "2"
    with pytest.raises(StaleTokenError):
        store.write("k", "3", 6)
    assert store.read("k") == "2", "a rejected write changes nothing"
    assert store.read("missing") is None


def test_it_is_safe_to_act_only_before_the_margin(leases, clock):
    a = acquire(leases, "a")
    margin = timedelta(seconds=2)
    assert leases.is_safe_to_act(a, margin) is True
    clock.advance(milliseconds=7999)
    assert leases.is_safe_to_act(a, margin) is True
    clock.advance(milliseconds=1)
    assert leases.is_safe_to_act(a, margin) is False, "inside the safety margin"
    renewed = leases.renew(a)
    assert renewed is not None
    assert leases.is_safe_to_act(renewed, margin) is True
    leases.release(renewed)
    assert leases.is_safe_to_act(renewed, margin) is False, "released"


def test_only_one_of_many_concurrent_callers_gets_the_lease(clock):
    def slow_now():
        time.sleep(0.001)  # lets the other threads in between the check and the update
        return clock()

    leases = LeaseManager(timedelta(seconds=10), slow_now)
    start = threading.Barrier(16)

    def attempt(i: int) -> Lease | None:
        start.wait()
        return leases.try_acquire(f"w{i}")

    with ThreadPoolExecutor(16) as pool:
        won = [lease for lease in pool.map(attempt, range(16)) if lease is not None]
    assert [lease.token for lease in won] == [1]


def test_a_lease_must_last_a_positive_time(clock):
    for seconds in (0, -1):
        with pytest.raises(ValueError):
            LeaseManager(timedelta(seconds=seconds), clock)
