"""Places orders and writes their events."""

import json

from database import Database
from orders import NewOrder, Order, OrderRefused


class OrderService:
    def __init__(self, db: Database) -> None:
        self._db = db

    def place(self, request: NewOrder) -> Order:
        """Saves the order and its OrderPlaced event together, or neither."""
        with self._db.transaction() as tables:
            order = tables.insert_order(request.customer, request.total_cents)
            payload = {
                "orderId": order.id,
                "customer": order.customer,
                "totalCents": order.total_cents,
            }
            tables.insert_event("OrderPlaced", json.dumps(payload, separators=(",", ":")))
            if order.customer == "blocked":
                raise OrderRefused(order.customer)
            return order
