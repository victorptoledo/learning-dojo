import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from circuit_breaker import CircuitBreaker, State
from errors import CircuitOpenError, TransientError
from resilient_client import ResilientClient
from retry_policy import RetryPolicy

RETRY = RetryPolicy(5, 0.1, 2, 0.5)


class FakeClock:
    """Seconds that the tests move by hand."""

    def __init__(self):
        self.seconds = 1000.0

    def __call__(self):
        return self.seconds


class Service:
    """Fails a number of times, and counts its calls."""

    def __init__(self, failures, error=None):
        self.failures = failures
        self.error = error or TransientError("down")
        self.calls = 0

    def __call__(self):
        self.calls += 1
        if self.calls <= self.failures:
            raise self.error
        return "ok"


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def sleeps():
    return []


def client(sleeps, clock, threshold=10):
    return ResilientClient(RETRY, CircuitBreaker(threshold, 30, clock), sleeps.append)


def fail(breaker, times=1):
    for _ in range(times):
        with pytest.raises(TransientError):
            breaker.call(Service(1))


def test_delays_grow_exponentially_and_are_capped():
    assert [RETRY.delay_before(attempt) for attempt in (1, 2, 3, 4, 5, 9)] == pytest.approx(
        [0, 0.1, 0.2, 0.4, 0.5, 0.5]
    )


def test_transient_failures_are_retried_with_the_backoff_delays(sleeps, clock):
    service = Service(2)
    assert client(sleeps, clock).execute(service) == "ok"
    assert service.calls == 3
    assert sleeps == pytest.approx([0.1, 0.2])


def test_permanent_failures_are_not_retried(sleeps, clock):
    service = Service(9, ValueError("400: bad request"))
    with pytest.raises(ValueError, match="400"):
        client(sleeps, clock).execute(service)
    assert (service.calls, sleeps) == (1, [])


def test_after_the_last_attempt_the_last_failure_is_raised(sleeps, clock):
    service = Service(99)
    with pytest.raises(TransientError):
        client(sleeps, clock).execute(service)
    assert (service.calls, len(sleeps)) == (5, 4)


def test_the_breaker_opens_after_consecutive_failures_and_fails_fast(clock):
    breaker, service = CircuitBreaker(3, 30, clock), Service(99)
    for _ in range(3):
        assert breaker.state is State.CLOSED
        with pytest.raises(TransientError):
            breaker.call(service)
    assert breaker.state is State.OPEN
    with pytest.raises(CircuitOpenError):
        breaker.call(service)
    assert service.calls == 3, "an open circuit does not call the dependency"


def test_any_exception_counts_as_a_failure(clock):
    breaker = CircuitBreaker(1, 30, clock)
    with pytest.raises(ZeroDivisionError):
        breaker.call(lambda: 1 // 0)
    assert breaker.state is State.OPEN


def test_a_success_resets_the_failure_count(clock):
    breaker = CircuitBreaker(3, 30, clock)
    fail(breaker, 2)
    assert breaker.call(Service(0)) == "ok"
    fail(breaker, 2)
    assert breaker.state is State.CLOSED, "only consecutive failures count"


def test_after_the_open_duration_one_trial_call_decides(clock):
    breaker = CircuitBreaker(2, 30, clock)
    fail(breaker, 2)
    clock.seconds += 29
    assert breaker.state is State.OPEN
    clock.seconds += 1
    assert breaker.state is State.HALF_OPEN
    fail(breaker)
    assert breaker.state is State.OPEN, "a failed trial opens it again"
    clock.seconds += 30
    assert breaker.call(Service(0)) == "ok"
    assert breaker.state is State.CLOSED
    fail(breaker)
    assert breaker.state is State.CLOSED, "the count starts again"


def test_retries_stop_as_soon_as_the_circuit_opens(sleeps, clock):
    service = Service(99)
    with pytest.raises(CircuitOpenError):
        client(sleeps, clock, threshold=2).execute(service)
    assert (service.calls, len(sleeps)) == (2, 2)


def test_calls_overlap(clock):
    breaker = CircuitBreaker(1, 30, clock)
    both = threading.Barrier(2, timeout=5)
    with ThreadPoolExecutor() as threads:
        calls = [threads.submit(breaker.call, both.wait) for _ in range(2)]
        assert sorted(call.result() for call in calls) == [0, 1]


def test_only_one_trial_runs_at_a_time(clock):
    breaker = CircuitBreaker(1, 30, clock)
    fail(breaker)
    clock.seconds += 30
    started, finish = threading.Event(), threading.Event()

    def trial():
        started.set()
        assert finish.wait(5)
        return "ok"

    with ThreadPoolExecutor() as threads:
        running = threads.submit(breaker.call, trial)
        assert started.wait(5)
        other = Service(0)
        refused = threads.submit(breaker.call, other)
        try:
            with pytest.raises(CircuitOpenError):
                refused.result(timeout=2)
        finally:
            finish.set()
        assert other.calls == 0
        assert running.result() == "ok"
    assert breaker.state is State.CLOSED
    assert breaker.call(other) == "ok"
