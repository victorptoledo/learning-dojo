import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from decision import Decision
from rate_limiter import RateLimiter
from token_bucket import TokenBucket

SECOND = timedelta(seconds=1)


def ms(milliseconds):
    return timedelta(milliseconds=milliseconds)


class ManualClock:
    """A clock the tests move by hand; calling it gives the nanoseconds."""

    def __init__(self):
        self.nanoseconds = 1_000_000_007

    def __call__(self):
        return self.nanoseconds

    def advance(self, duration):
        self.nanoseconds += duration // timedelta(microseconds=1) * 1000


@pytest.fixture
def clock():
    return ManualClock()


def test_a_bucket_starts_full_and_refuses_when_empty(clock):
    bucket = TokenBucket(3, 1, SECOND, clock)
    assert bucket.available() == 3
    assert [bucket.try_acquire() for _ in range(4)] == [True, True, True, False]
    assert bucket.available() == 0


def test_it_refills_continuously_and_never_above_capacity(clock):
    bucket = TokenBucket(10, 5, SECOND, clock)
    assert bucket.try_acquire(10)
    clock.advance(ms(500))
    assert bucket.available() == 2, "5 per second for half a second is 2.5 tokens"
    clock.advance(ms(100))
    assert bucket.available() == 3
    clock.advance(timedelta(hours=1))
    assert bucket.available() == 10


def test_many_small_steps_add_up_exactly(clock):
    bucket = TokenBucket(10, 3, SECOND, clock)
    bucket.try_acquire(10)
    for _ in range(999):
        clock.advance(ms(1))
        bucket.available()
    assert bucket.available() == 2
    clock.advance(ms(1))
    assert bucket.available() == 3


def test_retry_after_says_how_long_until_the_next_token(clock):
    bucket = TokenBucket(5, 5, SECOND, clock)
    assert bucket.retry_after() == ms(0)
    bucket.try_acquire(5)
    assert bucket.retry_after() == ms(200)
    clock.advance(ms(150))
    assert bucket.retry_after() == ms(50)
    clock.advance(ms(50))
    assert bucket.retry_after() == ms(0)


def test_waiting_for_retry_after_is_always_enough(clock):
    bucket = TokenBucket(3, 3, SECOND, clock)
    bucket.try_acquire(3)
    clock.advance(bucket.retry_after())
    assert bucket.available() == 1, "the wait is rounded up, not down"


def test_acquiring_several_tokens_is_all_or_nothing(clock):
    bucket = TokenBucket(5, 1, SECOND, clock)
    assert bucket.try_acquire(3)
    assert not bucket.try_acquire(3), "only 2 left"
    assert bucket.available() == 2, "a refused request takes nothing"


@pytest.mark.parametrize("arguments", [(0, 1, SECOND), (1, 0, SECOND), (1, 1, ms(0))])
def test_impossible_buckets_are_rejected(clock, arguments):
    with pytest.raises(ValueError):
        TokenBucket(*arguments, clock)


def test_the_limiter_keeps_one_bucket_per_client(clock):
    limiter = RateLimiter(2, 1, 10 * SECOND, clock)
    assert limiter.check("ada") == Decision(True, 1, ms(0))
    assert limiter.check("ada") == Decision(True, 0, ms(0))
    assert limiter.check("ada") == Decision(False, 0, 10 * SECOND)
    assert limiter.check("linus").allowed, "linus has another bucket"
    clock.advance(4 * SECOND)
    assert limiter.check("ada") == Decision(False, 0, 6 * SECOND)
    clock.advance(6 * SECOND)
    assert limiter.check("ada").allowed


def test_concurrent_requests_never_get_more_than_the_capacity(clock):
    limiter = RateLimiter(100, 1, timedelta(hours=1), clock)
    interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)  # switch threads as often as possible
    try:
        with ThreadPoolExecutor(16) as threads:
            decisions = list(threads.map(lambda _: limiter.check("hot-key"), range(1000)))
    finally:
        sys.setswitchinterval(interval)
    allowed = [decision.remaining for decision in decisions if decision.allowed]
    assert sorted(allowed) == list(range(100)), "each of 100 allowed requests leaves one less"
