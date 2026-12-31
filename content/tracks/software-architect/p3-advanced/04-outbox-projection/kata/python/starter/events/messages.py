"""The rows and events of the kata. Do not change them."""

from dataclasses import dataclass
from enum import Enum, auto
from typing import Protocol


class OrderStatus(Enum):
    PLACED = auto()
    CANCELLED = auto()


@dataclass(frozen=True)
class OrderRow:
    order_id: str
    customer_id: str
    amount_cents: int
    status: OrderStatus


class EventType(Enum):
    ORDER_PLACED = auto()
    ORDER_CANCELLED = auto()


@dataclass(frozen=True)
class Event:
    """An integration event. The id is unique per event."""

    id: str
    type: EventType
    order_id: str
    customer_id: str
    amount_cents: int


@dataclass(frozen=True)
class OutboxMessage:
    """A row of the outbox table."""

    event: Event
    sent: bool = False


class Broker(Protocol):
    """A message broker. Publishing may raise when it is down."""

    def publish(self, event: Event) -> None: ...


@dataclass(frozen=True)
class CustomerSummary:
    """One row of the read model."""

    customer_id: str
    open_orders: int = 0
    open_amount_cents: int = 0
