"""What happened to an order, in the past tense."""

from dataclasses import dataclass

from orders.ids import CustomerId, OrderId
from orders.money import Money


@dataclass(frozen=True)
class OrderSubmitted:
    order_id: OrderId
    customer_id: CustomerId
    total: Money


@dataclass(frozen=True)
class OrderCancelled:
    order_id: OrderId
    reason: str


type DomainEvent = OrderSubmitted | OrderCancelled
