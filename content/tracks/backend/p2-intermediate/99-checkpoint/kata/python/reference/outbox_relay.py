"""Publishes the events of the outbox. A scheduler would call it every second."""

from collections.abc import Callable
from datetime import datetime

from broker import BrokerUnavailable, MessageBroker
from database import Database
from orders import RelayResult


class OutboxRelay:
    def __init__(self, db: Database, broker: MessageBroker, now: Callable[[], datetime]) -> None:
        self._db = db
        self._broker = broker
        self._now = now

    def publish_pending(self, batch_size: int) -> RelayResult:
        """Publishes the next pending events in order, and stops at the first failure."""
        with self._db.transaction() as tables:
            pending = [e for e in tables.events() if e.published_at is None and not e.is_dead]
            published = 0
            for event in pending[:batch_size]:
                try:
                    self._broker.publish(event.event_id, event.type, event.payload)
                except BrokerUnavailable:
                    tables.save_event(event.failed())
                    return RelayResult(published, failed=True)
                tables.save_event(event.published(self._now()))
                published += 1
            return RelayResult(published, failed=False)
