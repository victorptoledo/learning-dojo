"""What sales hands out. Do not change it."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Quote:
    sku: str
    quantity: int
    total_cents: int


@dataclass(frozen=True)
class Order:
    order_id: str
    sku: str
    quantity: int
    total_cents: int
