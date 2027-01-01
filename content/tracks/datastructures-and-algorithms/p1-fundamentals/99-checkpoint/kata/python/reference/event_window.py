from collections import Counter, deque
from typing import NamedTuple


class _Event(NamedTuple):
    timestamp: int
    user: str
    latency: int


class EventWindow:
    """Answers questions about the events of the last window_millis milliseconds in O(1)."""

    def __init__(self, window_millis: int) -> None:
        if window_millis < 1:
            raise ValueError("the window must be at least 1 ms")
        self._window_millis = window_millis
        self._now = 0
        self._events: deque[_Event] = deque()
        self._maxima: deque[_Event] = deque()  # decreasing latencies, the front is the maximum
        self._per_user: Counter[str] = Counter()
        self._latency_sum = 0

    def record(self, timestamp: int, user: str, latency_ms: int) -> None:
        """Moves the clock to the timestamp and adds an event."""
        if not user.strip():
            raise ValueError("a user is required")
        if latency_ms < 0:
            raise ValueError("a latency cannot be negative")
        self.advance_to(timestamp)
        event = _Event(timestamp, user, latency_ms)
        self._events.append(event)
        self._per_user[user] += 1
        self._latency_sum += latency_ms
        while self._maxima and self._maxima[-1].latency < latency_ms:
            self._maxima.pop()  # smaller and older: it can never be the maximum again
        self._maxima.append(event)

    def advance_to(self, now: int) -> None:
        """Moves the clock forward and drops the events that left the window."""
        if now < self._now:
            raise ValueError(f"time cannot go back from {self._now} to {now}")
        self._now = now
        while self._events and self._events[0].timestamp <= now - self._window_millis:
            gone = self._events.popleft()
            self._latency_sum -= gone.latency
            self._per_user[gone.user] -= 1
            if not self._per_user[gone.user]:
                del self._per_user[gone.user]
            if self._maxima[0] is gone:
                self._maxima.popleft()

    def now(self) -> int:
        """The clock."""
        return self._now

    def count(self) -> int:
        """The events in the window."""
        return len(self._events)

    def distinct_users(self) -> int:
        """The users with at least one event in the window."""
        return len(self._per_user)

    def count_for(self, user: str) -> int:
        """The user's events in the window."""
        return self._per_user[user]

    def max_latency(self) -> int | None:
        """The largest latency in the window."""
        return self._maxima[0].latency if self._maxima else None

    def average_latency(self) -> float | None:
        """The mean latency in the window."""
        return self._latency_sum / len(self._events) if self._events else None
