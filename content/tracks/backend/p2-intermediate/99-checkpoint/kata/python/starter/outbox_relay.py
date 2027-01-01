"""Publishes the events of the outbox. A scheduler would call it every second."""

from collections.abc import Callable
from datetime import datetime

from broker import MessageBroker
from database import Database
from orders import RelayResult


class OutboxRelay:
    def __init__(self, db: Database, broker: MessageBroker, now: Callable[[], datetime]) -> None:
        self._db = db
        self._broker = broker
        self._now = now

    def publish_pending(self, batch_size: int) -> RelayResult:
        """Publishes the next pending events in order, and stops at the first failure."""
        raise NotImplementedError("todo publish the pending events in order")
