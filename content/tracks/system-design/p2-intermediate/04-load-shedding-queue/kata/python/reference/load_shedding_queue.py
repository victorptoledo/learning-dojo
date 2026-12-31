import threading
from collections import deque
from collections.abc import Callable
from datetime import datetime, timedelta

from queue_types import Priority, QueueStats


class LoadSheddingQueue:
    """A bounded work queue that sheds low-priority work and drops jobs past their deadline."""

    def __init__(
        self, capacity: int, sheddable_limit: int, max_wait: timedelta, now: Callable[[], datetime]
    ) -> None:
        if capacity < 1 or not 0 <= sheddable_limit <= capacity:
            raise ValueError("need capacity >= 1 and 0 <= sheddable_limit <= capacity")
        if max_wait <= timedelta(0):
            raise ValueError("max_wait must be positive")
        self._capacity = capacity
        self._sheddable_limit = sheddable_limit
        self._max_wait = max_wait
        self._now = now
        self._critical: deque[tuple[str, datetime]] = deque()
        self._sheddable: deque[tuple[str, datetime]] = deque()
        self._accepted = self._rejected = self._shed = self._expired = self._served = 0
        self._lock = threading.Lock()

    def offer(self, job: str, priority: Priority) -> bool:
        """True if the job was queued."""
        with self._lock:
            now = self._now()
            self._drop_expired(now)
            queued = len(self._critical) + len(self._sheddable)
            if priority is Priority.SHEDDABLE:
                queue, ok = self._sheddable, queued < self._sheddable_limit
            else:
                if queued >= self._capacity and self._sheddable:
                    self._sheddable.pop()  # the newest one
                    self._shed += 1
                    queued -= 1
                queue, ok = self._critical, queued < self._capacity
            if ok:
                queue.append((job, now))
                self._accepted += 1
            else:
                self._rejected += 1
            return ok

    def poll(self) -> str | None:
        """The next live job: critical first, oldest first."""
        with self._lock:
            self._drop_expired(self._now())
            queue = self._critical or self._sheddable
            if not queue:
                return None
            self._served += 1
            return queue.popleft()[0]

    def size(self) -> int:
        """Live jobs queued."""
        with self._lock:
            self._drop_expired(self._now())
            return len(self._critical) + len(self._sheddable)

    def stats(self) -> QueueStats:
        with self._lock:
            return QueueStats(
                self._accepted, self._rejected, self._shed, self._expired, self._served
            )

    def _drop_expired(self, now: datetime) -> None:
        for queue in (self._critical, self._sheddable):
            while queue and now - queue[0][1] >= self._max_wait:
                queue.popleft()
                self._expired += 1
