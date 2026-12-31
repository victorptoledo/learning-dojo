from dataclasses import dataclass

from shop.infra.order_table import OrderRow


@dataclass(frozen=True)
class OrderLine:
    """One product in an order."""

    sku: str
    quantity: int
    unit_price_cents: int

    def __post_init__(self) -> None:
        if self.quantity <= 0 or self.unit_price_cents < 0:
            raise ValueError(f"bad line for {self.sku}")

    @property
    def total_cents(self) -> int:
        return self.quantity * self.unit_price_cents


@dataclass(frozen=True)
class Order:
    """An order in the currency the customer pays in."""

    id: str
    currency: str
    lines: tuple[OrderLine, ...]

    def __post_init__(self) -> None:
        if not self.lines:
            raise ValueError("an order needs at least one line")

    @property
    def total_cents(self) -> int:
        return sum(line.total_cents for line in self.lines)

    def to_row(self, total_euro_cents: int) -> OrderRow:
        """The row the order table stores."""
        return OrderRow(self.id, len(self.lines), total_euro_cents)
