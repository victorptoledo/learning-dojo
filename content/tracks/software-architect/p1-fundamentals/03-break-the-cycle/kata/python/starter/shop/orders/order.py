from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum, auto


class OrderStatus(Enum):
    PLACED = auto()
    INVOICED = auto()
    PAID = auto()


@dataclass(frozen=True)
class OrderLine:
    """One product in an order."""

    sku: str
    quantity: int
    unit_price_cents: int

    def __post_init__(self) -> None:
        if self.quantity <= 0 or self.unit_price_cents < 0:
            raise ValueError(f"bad line for {self.sku}")


class Order:
    """An order and where it is in its life."""

    def __init__(self, order_id: str, customer: str, lines: Iterable[OrderLine]) -> None:
        self.id = order_id
        self.customer = customer
        self.lines = tuple(lines)
        self.status = OrderStatus.PLACED
        self.invoice_id: str | None = None
        if not self.lines:
            raise ValueError("an order needs at least one line")

    def mark_invoiced(self, invoice_id: str) -> None:
        self._require(OrderStatus.PLACED)
        self.invoice_id = invoice_id
        self.status = OrderStatus.INVOICED

    def mark_paid(self) -> None:
        self._require(OrderStatus.INVOICED)
        self.status = OrderStatus.PAID

    def _require(self, status: OrderStatus) -> None:
        if self.status is not status:
            raise RuntimeError(f"order {self.id} is {self.status.name}")
