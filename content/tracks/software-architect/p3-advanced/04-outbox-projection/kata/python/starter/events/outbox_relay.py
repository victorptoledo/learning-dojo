from events.database import Database
from events.messages import Broker


class OutboxRelay:
    """Moves events from the outbox to the broker, at least once and in order."""

    def __init__(self, db: Database, broker: Broker) -> None:
        self._db = db
        self._broker = broker

    def relay(self) -> int:
        """Publishes the unsent messages and returns how many were published."""
        raise NotImplementedError("todo relay the outbox")
