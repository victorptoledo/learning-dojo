"""Calls through the circuit breaker and retries transient failures with backoff."""

import itertools
import time
from collections.abc import Callable

from circuit_breaker import CircuitBreaker
from errors import TransientError
from retry_policy import RetryPolicy


class ResilientClient:
    def __init__(
        self,
        retry: RetryPolicy,
        breaker: CircuitBreaker,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._retry = retry
        self._breaker = breaker
        self._sleep = sleep

    def execute[T](self, call: Callable[[], T]) -> T:
        """The result of the first attempt that works."""
        for attempt in itertools.count(1):
            try:
                return self._breaker.call(call)
            except TransientError:
                if attempt >= self._retry.max_attempts:
                    raise
            self._sleep(self._retry.delay_before(attempt + 1))
        raise AssertionError("unreachable")
