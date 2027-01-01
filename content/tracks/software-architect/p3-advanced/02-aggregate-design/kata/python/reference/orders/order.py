from collections.abc import Iterable
from enum import Enum, auto

from orders.events import DomainEvent, OrderCancelled, OrderSubmitted
from orders.ids import CustomerId, OrderId
from orders.money import Money
from orders.order_line import OrderLine


class OrderStatus(Enum):
    DRAFT = auto()
    SUBMITTED = auto()
    CANCELLED = auto()


MAX_LINES = 10
LIMIT_CENTS = 1_000_000


class Order:
    """The aggregate root: every change goes through a method that keeps the invariants."""

    def __init__(self, id: OrderId, customer_id: CustomerId, currency: str) -> None:
        self._id = id
        self._customer_id = customer_id
        self._currency = Money.zero(currency).currency
        self._status = OrderStatus.DRAFT
        self._lines: tuple[OrderLine, ...] = ()
        self._events: list[DomainEvent] = []

    @property
    def id(self) -> OrderId:
        return self._id

    @property
    def customer_id(self) -> CustomerId:
        return self._customer_id

    @property
    def currency(self) -> str:
        return self._currency

    @property
    def status(self) -> OrderStatus:
        return self._status

    @property
    def lines(self) -> tuple[OrderLine, ...]:
        return self._lines

    @property
    def total(self) -> Money:
        return self._total_of(self._lines)

    def add_line(self, sku: str, quantity: int, unit_price: Money) -> None:
        self._require_draft()
        if quantity < 1 or unit_price.currency != self._currency:
            raise ValueError(f"bad line for {sku}")
        lines = {line.sku: line for line in self._lines}
        old = lines.get(sku)
        if old is not None and old.unit_price != unit_price:
            raise ValueError(f"price changed for {sku}")
        if old is None and len(lines) == MAX_LINES:
            raise RuntimeError("an order has at most 10 lines")
        lines[sku] = OrderLine(sku, quantity + (old.quantity if old else 0), unit_price)
        if self._total_of(lines.values()).cents > LIMIT_CENTS:
            raise RuntimeError("order total above limit")
        self._lines = tuple(lines.values())

    def remove_line(self, sku: str) -> None:
        self._require_draft()
        rest = [line for line in self._lines if line.sku != sku]
        if len(rest) == len(self._lines):
            raise ValueError(f"no line for {sku}")
        self._lines = tuple(rest)

    def submit(self) -> None:
        self._require_draft()
        if not self._lines:
            raise RuntimeError("an empty order cannot be submitted")
        self._status = OrderStatus.SUBMITTED
        self._events.append(OrderSubmitted(self._id, self._customer_id, self.total))

    def cancel(self, reason: str) -> None:
        if self._status is OrderStatus.CANCELLED:
            raise RuntimeError("order is CANCELLED")
        self._status = OrderStatus.CANCELLED
        self._events.append(OrderCancelled(self._id, reason))

    def pull_events(self) -> list[DomainEvent]:
        pulled, self._events = self._events, []
        return pulled

    def _require_draft(self) -> None:
        if self._status is not OrderStatus.DRAFT:
            raise RuntimeError(f"order is {self._status.name}")

    def _total_of(self, lines: Iterable[OrderLine]) -> Money:
        return sum((line.total for line in lines), Money.zero(self._currency))
