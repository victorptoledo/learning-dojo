"""What orders publishes."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class OrderConfirmation:
    order_id: str
    goods_cents: int
    carrier: str
    shipping_cents: int


class Orders(Protocol):
    def place(self, order_id: str, quantities: Mapping[str, int]) -> OrderConfirmation:
        """Places an order for these quantities by sku, and ships it."""
        ...
