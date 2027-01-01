from dataclasses import dataclass

from orders.money import Money


@dataclass(frozen=True)
class OrderLine:
    """A line inside the order aggregate; only the root creates and replaces them."""

    sku: str
    quantity: int
    unit_price: Money

    @property
    def total(self) -> Money:
        return self.unit_price * self.quantity
