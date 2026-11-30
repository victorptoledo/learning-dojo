from collections.abc import Callable
from datetime import datetime, timedelta

from channel import Channel
from messages import Message


class DeduplicatingChannel:
    """Decorator: drops a message equal to one delivered less than `window` ago. Only
    successful deliveries count, so a failed send can be retried at once."""

    def __init__(self, inner: Channel, clock: Callable[[], datetime], window: timedelta) -> None:
        if window <= timedelta(0):
            raise ValueError("window must be positive")
        self._inner = inner
        self._clock = clock
        self._window = window
        self._last_delivered: dict[Message, datetime] = {}

    def deliver(self, message: Message) -> None:
        now = self._clock()
        last = self._last_delivered.get(message)
        if last is not None and now - last < self._window:
            return
        self._inner.deliver(message)
        self._last_delivered[message] = now
