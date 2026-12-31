from dataclasses import replace

from events.database import Database
from events.messages import Broker


class OutboxRelay:
    """Moves events from the outbox to the broker, at least once and in order."""

    def __init__(self, db: Database, broker: Broker) -> None:
        self._db = db
        self._broker = broker

    def relay(self) -> int:
        """Publishes the unsent messages and returns how many were published."""
        published = 0
        for position, message in enumerate(self._db.outbox()):
            if message.sent:
                continue
            try:
                self._broker.publish(message.event)
            except Exception:
                break
            with self._db.transaction() as tx:
                tx.outbox[position] = replace(message, sent=True)
            published += 1
        return published
