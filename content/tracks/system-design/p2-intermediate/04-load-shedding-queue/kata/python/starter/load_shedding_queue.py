from collections.abc import Callable
from datetime import datetime, timedelta

from queue_types import Priority, QueueStats


class LoadSheddingQueue:
    """A bounded work queue that sheds low-priority work and drops jobs past their deadline."""

    def __init__(
        self, capacity: int, sheddable_limit: int, max_wait: timedelta, now: Callable[[], datetime]
    ) -> None:
        raise NotImplementedError("todo queue")

    def offer(self, job: str, priority: Priority) -> bool:
        """True if the job was queued."""
        raise NotImplementedError("todo offer")

    def poll(self) -> str | None:
        """The next live job: critical first, oldest first."""
        raise NotImplementedError("todo poll")

    def size(self) -> int:
        """Live jobs queued."""
        raise NotImplementedError("todo size")

    def stats(self) -> QueueStats:
        raise NotImplementedError("todo stats")
