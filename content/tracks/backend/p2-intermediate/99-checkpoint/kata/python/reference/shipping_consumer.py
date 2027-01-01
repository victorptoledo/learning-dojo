"""Creates one shipment per order, however often its event arrives."""

import json

from database import Database
from orders import DuplicateEvent


class ShippingConsumer:
    def __init__(self, db: Database) -> None:
        self._db = db

    def handle(self, event_id: str, type: str, payload: str) -> bool:
        """True when the event was processed now, False when there was nothing to do."""
        if type != "OrderPlaced":
            return False
        order_id = int(json.loads(payload)["orderId"])
        try:
            with self._db.transaction() as tables:
                tables.insert_processed(event_id)
                tables.insert_shipment(order_id)
        except DuplicateEvent:
            return False
        return True
