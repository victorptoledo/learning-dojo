from typing import assert_never

from order_state import Cancelled, Created, Delivered, OrderState, Paid, Shipped


class Order:
    """An order delegates every transition to its current state and keeps the states it went
    through."""

    def __init__(self, order_id: str, total_cents: int) -> None:
        self.order_id = order_id
        self._history: list[OrderState] = [Created(total_cents)]

    @property
    def state(self) -> OrderState:
        return self._history[-1]

    @property
    def history(self) -> tuple[OrderState, ...]:
        return tuple(self._history)

    @property
    def status(self) -> str:
        return self.state.name.upper()

    def pay(self) -> None:
        self._move_to(self.state.pay())

    def ship(self, tracking: str | None) -> None:
        self._move_to(self.state.ship(tracking))

    def deliver(self) -> None:
        self._move_to(self.state.deliver())

    def cancel(self, reason: str) -> None:
        self._move_to(self.state.cancel(reason))

    def describe(self) -> str:
        match self.state:
            case Created():
                text = "created"
            case Paid(total_cents=total):
                text = f"paid {money(total)}"
            case Shipped(tracking=tracking):
                text = f"shipped with {tracking}"
            case Delivered(tracking=tracking):
                text = f"delivered with {tracking}"
            case Cancelled(reason=reason, refunded_cents=refunded):
                text = f"cancelled ({reason}), refunded {money(refunded)}"
            case other:
                assert_never(other)
        return f"{self.order_id}: {text}"

    def _move_to(self, state: OrderState) -> None:
        self._history.append(state)


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"
