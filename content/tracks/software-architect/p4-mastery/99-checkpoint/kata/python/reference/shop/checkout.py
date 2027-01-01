from collections.abc import Iterable
from dataclasses import dataclass

from shop.pricing.api import Category, PriceRequest, Pricing


@dataclass(frozen=True)
class CartLine:
    """One line of a cart."""

    sku: str
    category: Category
    unit_price_cents: int
    quantity: int


class Checkout:
    """Totals a cart through the pricing port: it cannot tell which engine answers."""

    def __init__(self, pricing: Pricing) -> None:
        self._pricing = pricing

    def total_cents(self, lines: Iterable[CartLine], member: bool) -> int:
        return sum(
            self._pricing.price_cents(
                PriceRequest(line.category, line.unit_price_cents, line.quantity, member)
            )
            for line in lines
        )
