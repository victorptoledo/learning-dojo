"""A token bucket with exact arithmetic."""

import math
import threading
import time
from collections.abc import Callable
from datetime import timedelta
from fractions import Fraction


class TokenBucket:
    """Starts full and refills continuously. Safe to use from many threads.

    Tokens are counted in nanoseconds of refill, so the arithmetic is exact: one token is worth
    `period` units, and every elapsed nanosecond adds `refill` units.
    """

    def __init__(
        self,
        capacity: int,
        refill_tokens: int,
        refill_period: timedelta,
        now: Callable[[], int] = time.monotonic_ns,
    ) -> None:
        if capacity < 1 or refill_tokens < 1 or refill_period <= timedelta(0):
            raise ValueError("capacity, refill and period must be positive")
        self._period = refill_period // timedelta(microseconds=1) * 1000
        self._refill = refill_tokens
        self._full = capacity * self._period
        self._units = self._full
        self._now = now
        self._last = now()
        self._lock = threading.Lock()

    def try_acquire(self, tokens: int = 1) -> bool:
        """Takes the tokens if they are all there; otherwise takes nothing."""
        with self._lock:
            needed = tokens * self._period
            if self._refilled() < needed:
                return False
            self._units -= needed
            return True

    def available(self) -> int:
        """Whole tokens now."""
        with self._lock:
            return self._refilled() // self._period

    def retry_after(self) -> timedelta:
        """How long until one token is available: zero if one already is."""
        with self._lock:
            missing = max(0, self._period - self._refilled())
        nanoseconds = math.ceil(Fraction(missing, self._refill))
        return timedelta(microseconds=math.ceil(Fraction(nanoseconds, 1000)))

    def _refilled(self) -> int:
        """The units now. Needs the lock."""
        now = self._now()
        self._units = min(self._full, self._units + (now - self._last) * self._refill)
        self._last = now
        return self._units
