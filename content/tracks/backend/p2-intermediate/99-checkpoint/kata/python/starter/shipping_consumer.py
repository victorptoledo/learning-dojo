"""Creates one shipment per order, however often its event arrives."""

from database import Database


class ShippingConsumer:
    def __init__(self, db: Database) -> None:
        self._db = db

    def handle(self, event_id: str, type: str, payload: str) -> bool:
        """True when the event was processed now, False when there was nothing to do."""
        raise NotImplementedError(
            "todo insert the processed event and the shipment in one transaction"
        )
