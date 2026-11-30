from order_state import Cancelled, Created, Delivered, OrderState, Paid, Shipped


class Order:
    """Naive: the states are frozen dataclasses and the transitions are delegated, but
    describe() asks the state what it is with isinstance. The structure tests must catch it."""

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
        self._history.append(self.state.pay())

    def ship(self, tracking: str | None) -> None:
        self._history.append(self.state.ship(tracking))

    def deliver(self) -> None:
        self._history.append(self.state.deliver())

    def cancel(self, reason: str) -> None:
        self._history.append(self.state.cancel(reason))

    def describe(self) -> str:
        state = self.state
        if isinstance(state, Paid):
            return f"{self.order_id}: paid {money(state.total_cents)}"
        if isinstance(state, Shipped):
            return f"{self.order_id}: shipped with {state.tracking}"
        if isinstance(state, Delivered):
            return f"{self.order_id}: delivered with {state.tracking}"
        if isinstance(state, Cancelled):
            return f"{self.order_id}: cancelled ({state.reason}), refunded {money(state.refunded_cents)}"
        return f"{self.order_id}: created"


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"
