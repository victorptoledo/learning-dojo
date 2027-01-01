"""A token bucket with exact arithmetic."""

import time
from collections.abc import Callable
from datetime import timedelta


class TokenBucket:
    """Starts full and refills continuously. Safe to use from many threads."""

    def __init__(
        self,
        capacity: int,
        refill_tokens: int,
        refill_period: timedelta,
        now: Callable[[], int] = time.monotonic_ns,
    ) -> None:
        # TODO: check the arguments and start full.
        self._now = now

    def try_acquire(self, tokens: int = 1) -> bool:
        """Takes the tokens if they are all there; otherwise takes nothing."""
        raise NotImplementedError("todo refill, then take all of the tokens or none")

    def available(self) -> int:
        """Whole tokens now."""
        raise NotImplementedError("todo refill, then count the whole tokens")

    def retry_after(self) -> timedelta:
        """How long until one token is available: zero if one already is."""
        raise NotImplementedError("todo refill, then work out the wait")
