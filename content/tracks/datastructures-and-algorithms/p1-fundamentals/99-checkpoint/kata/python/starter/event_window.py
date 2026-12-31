class EventWindow:
    """Answers questions about the events of the last window_millis milliseconds in O(1)."""

    def __init__(self, window_millis: int) -> None:
        raise NotImplementedError("todo event window")

    def record(self, timestamp: int, user: str, latency_ms: int) -> None:
        """Moves the clock to the timestamp and adds an event."""
        raise NotImplementedError("todo record")

    def advance_to(self, now: int) -> None:
        """Moves the clock forward and drops the events that left the window."""
        raise NotImplementedError("todo advance to")

    def now(self) -> int:
        """The clock."""
        raise NotImplementedError("todo now")

    def count(self) -> int:
        """The events in the window."""
        raise NotImplementedError("todo count")

    def distinct_users(self) -> int:
        """The users with at least one event in the window."""
        raise NotImplementedError("todo distinct users")

    def count_for(self, user: str) -> int:
        """The user's events in the window."""
        raise NotImplementedError("todo count for a user")

    def max_latency(self) -> int | None:
        """The largest latency in the window."""
        raise NotImplementedError("todo max latency")

    def average_latency(self) -> float | None:
        """The mean latency in the window."""
        raise NotImplementedError("todo average latency")
