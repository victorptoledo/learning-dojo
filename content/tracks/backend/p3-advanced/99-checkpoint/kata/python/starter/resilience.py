"""The retry policy and the breaker from the Resilient Client kata. Written for you."""

import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta

from rate_provider import TransientError


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """At most `max_attempts` attempts; the waits, in seconds, grow up to `max_delay`."""

    max_attempts: int
    initial_delay: float
    multiplier: float
    max_delay: float

    def delay_before(self, attempt: int) -> float:
        """The wait before this attempt (2 is the first retry)."""
        if attempt < 2:
            return 0
        return min(self.initial_delay * self.multiplier ** (attempt - 2), self.max_delay)


class CircuitOpenError(Exception):
    """The circuit is open: the call was not even attempted."""


class CircuitBreaker:
    """Only a TransientError counts as a failure: a wrong request (an unknown currency) says
    nothing about the health of the service. Concurrent callers wait for each other here."""

    def __init__(
        self, failure_threshold: int, open_duration: timedelta, now: Callable[[], datetime]
    ) -> None:
        self.open_duration = open_duration
        self._failure_threshold = failure_threshold
        self._now = now
        self._failures = 0
        self._opened_at: datetime | None = None
        self._lock = threading.Lock()

    def call[T](self, action: Callable[[], T]) -> T:
        """Runs the action, or raises CircuitOpenError without running it."""
        with self._lock:
            if self._opened_at and self._now() < self._opened_at + self.open_duration:
                raise CircuitOpenError("circuit open")
            try:
                result = action()
            except TransientError:
                self._failures += 1
                if self._opened_at or self._failures >= self._failure_threshold:
                    self._opened_at = self._now()
                raise
            self._failures = 0
            self._opened_at = None
            return result
