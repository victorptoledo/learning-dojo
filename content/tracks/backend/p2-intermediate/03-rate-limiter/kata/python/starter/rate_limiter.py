"""One token bucket per client."""

import time
from collections.abc import Callable
from datetime import timedelta

from decision import Decision


class RateLimiter:
    """A client is an API key, a user id or an IP address."""

    def __init__(
        self,
        capacity: int,
        refill_tokens: int,
        refill_period: timedelta,
        now: Callable[[], int] = time.monotonic_ns,
    ) -> None:
        # TODO: remember what a new bucket needs.
        self._now = now

    def check(self, client: str) -> Decision:
        raise NotImplementedError("todo decide with the bucket of the client")
