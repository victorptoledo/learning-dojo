from dataclasses import replace

from events.database import Database
from events.messages import Broker, Event, EventType, OrderRow, OrderStatus


class OrderService:
    """Places and cancels orders. Today it writes to two systems and hopes."""

    def __init__(self, db: Database, broker: Broker) -> None:
        self._db = db
        self._broker = broker

    def place(self, order_id: str, customer_id: str, amount_cents: int) -> None:
        with self._db.transaction() as tx:
            if order_id in tx.orders:
                raise ValueError(f"duplicate order {order_id}")
            tx.orders[order_id] = OrderRow(order_id, customer_id, amount_cents, OrderStatus.PLACED)
            self._broker.publish(
                Event(
                    f"evt-{order_id}-placed",
                    EventType.ORDER_PLACED,
                    order_id,
                    customer_id,
                    amount_cents,
                )
            )
            if amount_cents < 1:
                raise ValueError(f"bad amount {amount_cents}")

    def cancel(self, order_id: str) -> None:
        row = self._db.orders().get(order_id)
        if row is None:
            raise ValueError(f"unknown order {order_id}")
        with self._db.transaction() as tx:
            tx.orders[order_id] = replace(row, status=OrderStatus.CANCELLED)
        self._broker.publish(
            Event(
                f"evt-{order_id}-cancelled",
                EventType.ORDER_CANCELLED,
                order_id,
                row.customer_id,
                row.amount_cents,
            )
        )
