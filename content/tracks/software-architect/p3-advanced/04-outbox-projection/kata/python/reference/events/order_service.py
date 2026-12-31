from dataclasses import replace

from events.database import Database
from events.messages import Event, EventType, OrderRow, OrderStatus, OutboxMessage


class OrderService:
    """Places and cancels orders, writing each change and its event in one transaction."""

    def __init__(self, db: Database) -> None:
        self._db = db

    def place(self, order_id: str, customer_id: str, amount_cents: int) -> None:
        if amount_cents < 1:
            raise ValueError(f"bad amount {amount_cents}")
        with self._db.transaction() as tx:
            if order_id in tx.orders:
                raise ValueError(f"duplicate order {order_id}")
            tx.orders[order_id] = OrderRow(order_id, customer_id, amount_cents, OrderStatus.PLACED)
            event = Event(
                f"evt-{order_id}-placed",
                EventType.ORDER_PLACED,
                order_id,
                customer_id,
                amount_cents,
            )
            tx.outbox.append(OutboxMessage(event))

    def cancel(self, order_id: str) -> None:
        with self._db.transaction() as tx:
            row = tx.orders.get(order_id)
            if row is None:
                raise ValueError(f"unknown order {order_id}")
            if row.status is OrderStatus.CANCELLED:
                raise RuntimeError(f"order already cancelled {order_id}")
            tx.orders[order_id] = replace(row, status=OrderStatus.CANCELLED)
            event = Event(
                f"evt-{order_id}-cancelled",
                EventType.ORDER_CANCELLED,
                order_id,
                row.customer_id,
                row.amount_cents,
            )
            tx.outbox.append(OutboxMessage(event))
