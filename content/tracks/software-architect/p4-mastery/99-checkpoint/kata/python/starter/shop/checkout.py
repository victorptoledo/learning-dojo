from collections.abc import Iterable
from dataclasses import dataclass

from legacy.price_engine import PriceEngine


@dataclass(frozen=True)
class CartLine:
    """One line of a cart. `category_code` is a code of the pricing engine."""

    sku: str
    category_code: str
    unit_price_cents: int
    quantity: int


class Checkout:
    """Totals a cart, straight from the legacy engine."""

    def __init__(self) -> None:
        self._engine = PriceEngine()

    def total_cents(self, lines: Iterable[CartLine], member: bool) -> int:
        customer = "M" if member else "G"
        return sum(
            self._engine.calc(line.category_code, line.unit_price_cents, line.quantity, customer)
            for line in lines
        )
