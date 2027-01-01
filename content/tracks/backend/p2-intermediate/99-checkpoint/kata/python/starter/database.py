"""A database in memory, with transactions. Written for you."""

import threading
import uuid
from collections.abc import Iterator
from contextlib import contextmanager

from orders import DuplicateEvent, Order, OutboxEvent


class Tables:
    """What a transaction reads and writes."""

    def __init__(self) -> None:
        self._orders: dict[int, Order] = {}
        self._events: dict[int, OutboxEvent] = {}
        self._shipments: list[int] = []
        self._processed: set[str] = set()

    def insert_order(self, customer: str, total_cents: int) -> Order:
        order = Order(len(self._orders) + 1, customer, total_cents)
        self._orders[order.id] = order
        return order

    def insert_event(self, type: str, payload: str) -> OutboxEvent:
        event = OutboxEvent(len(self._events) + 1, str(uuid.uuid4()), type, payload)
        self._events[event.id] = event
        return event

    def save_event(self, event: OutboxEvent) -> None:
        """Replaces the event with the same id."""
        self._events[event.id] = event

    def insert_shipment(self, order_id: int) -> None:
        self._shipments.append(order_id)

    def insert_processed(self, event_id: str) -> None:
        """Raises DuplicateEvent if the event id is already there."""
        if event_id in self._processed:
            raise DuplicateEvent(event_id)
        self._processed.add(event_id)

    def orders(self) -> list[Order]:
        return list(self._orders.values())

    def events(self) -> list[OutboxEvent]:
        """Every event of the outbox, in the order they were written."""
        return list(self._events.values())

    def shipments(self) -> list[int]:
        """The order id of every shipment."""
        return list(self._shipments)

    def copy(self) -> Tables:
        tables = Tables()
        tables._orders = dict(self._orders)
        tables._events = dict(self._events)
        tables._shipments = list(self._shipments)
        tables._processed = set(self._processed)
        return tables


class Database:
    def __init__(self) -> None:
        self._committed = Tables()
        self._lock = threading.Lock()

    @contextmanager
    def transaction(self) -> Iterator[Tables]:
        """Commits at the end of the block, and keeps nothing of it when the block raises.
        Transactions run one at a time."""
        with self._lock:
            tables = self._committed.copy()
            yield tables
            self._committed = tables
