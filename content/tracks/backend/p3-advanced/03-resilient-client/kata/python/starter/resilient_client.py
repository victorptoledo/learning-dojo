"""Calls through the circuit breaker and retries transient failures with backoff."""

import time
from collections.abc import Callable

from circuit_breaker import CircuitBreaker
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
        raise NotImplementedError(
            "todo retry transient failures, with a delay before each new attempt"
        )
