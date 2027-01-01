"""One token bucket per client."""

import threading
import time
from collections.abc import Callable
from datetime import timedelta
from functools import partial

from decision import Decision
from token_bucket import TokenBucket


class RateLimiter:
    """A client is an API key, a user id or an IP address."""

    def __init__(
        self,
        capacity: int,
        refill_tokens: int,
        refill_period: timedelta,
        now: Callable[[], int] = time.monotonic_ns,
    ) -> None:
        self._new_bucket = partial(TokenBucket, capacity, refill_tokens, refill_period, now)
        self._buckets: dict[str, TokenBucket] = {}
        self._lock = threading.Lock()

    def check(self, client: str) -> Decision:
        with self._lock:
            bucket = self._buckets.get(client)
            if bucket is None:
                bucket = self._buckets[client] = self._new_bucket()
            allowed = bucket.try_acquire()
            wait = timedelta(0) if allowed else bucket.retry_after()
            return Decision(allowed, bucket.available(), wait)
