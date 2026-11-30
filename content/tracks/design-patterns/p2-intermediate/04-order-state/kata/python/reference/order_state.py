"""The state of an order. Each state is a frozen dataclass that carries only the data that
exists in that state and overrides only the transitions it allows; the rest are refused by the
base class."""

from dataclasses import dataclass

from errors import IllegalTransition


class OrderState:
    name = "?"

    def pay(self) -> "OrderState":
        raise self._refused("pay")

    def ship(self, tracking: str | None) -> "OrderState":
        raise self._refused("ship")

    def deliver(self) -> "OrderState":
        raise self._refused("deliver")

    def cancel(self, reason: str) -> "OrderState":
        raise self._refused("cancel")

    def _refused(self, action: str) -> IllegalTransition:
        return IllegalTransition(f"cannot {action} an order that is {self.name}")


@dataclass(frozen=True)
class Created(OrderState):
    total_cents: int
    name = "created"

    def pay(self) -> OrderState:
        return Paid(self.total_cents)

    def cancel(self, reason: str) -> OrderState:
        return Cancelled(reason, 0)


@dataclass(frozen=True)
class Paid(OrderState):
    total_cents: int
    name = "paid"

    def ship(self, tracking: str | None) -> OrderState:
        if tracking is None or not tracking.strip():
            raise ValueError("a shipment needs a tracking number")
        return Shipped(tracking)

    def cancel(self, reason: str) -> OrderState:
        return Cancelled(reason, self.total_cents)


@dataclass(frozen=True)
class Shipped(OrderState):
    tracking: str
    name = "shipped"

    def deliver(self) -> OrderState:
        return Delivered(self.tracking)


@dataclass(frozen=True)
class Delivered(OrderState):
    tracking: str
    name = "delivered"


@dataclass(frozen=True)
class Cancelled(OrderState):
    reason: str
    refunded_cents: int
    name = "cancelled"
