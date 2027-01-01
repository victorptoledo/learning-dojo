from datetime import timedelta

from fake_clock import FakeClock
from lease_manager import LeaseManager


def test_the_first_lease_gets_token_one_and_blocks_others():
    leases = LeaseManager(timedelta(seconds=10), FakeClock())
    lease = leases.try_acquire("worker-a")
    assert lease is not None
    assert lease.token == 1
    assert leases.try_acquire("worker-b") is None
