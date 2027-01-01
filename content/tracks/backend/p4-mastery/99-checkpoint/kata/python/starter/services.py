"""The three services and their fakes, which live outside the process: a crash does not reset them.
Every call is idempotent by `saga_id`. Written for you."""

from typing import Protocol


class StepFailed(Exception):
    """A service refused the step for a business reason (out of stock, card declined)."""


class Crash(Exception):
    """Stands for the process dying in the middle of a saga (a deploy, an out-of-memory kill). It is
    not a business failure: nothing should catch it. What was saved before it is all that a later
    run has."""


class Inventory(Protocol):
    def reserve(self, saga_id: str, sku: str, quantity: int) -> None:
        """Raises StepFailed when it is out of stock."""
        ...

    def release(self, saga_id: str) -> None:
        """Gives back what this saga reserved; nothing if it reserved nothing."""
        ...


class Payments(Protocol):
    def charge(self, saga_id: str, cents: int) -> None:
        """Raises StepFailed when the card is declined."""
        ...

    def refund(self, saga_id: str) -> None:
        """Gives back what this saga charged; nothing if it charged nothing."""
        ...


class Shipping(Protocol):
    def schedule(self, saga_id: str, address: str) -> None:
        """Raises StepFailed when nobody can deliver there."""
        ...


class FakeInventory:
    def __init__(self) -> None:
        self.stock = {"BOOK": 100, "LAMP": 2}
        self.reservations: dict[str, tuple[str, int]] = {}
        self.crash_on_next_release = False

    def reserve(self, saga_id: str, sku: str, quantity: int) -> None:
        if saga_id in self.reservations:
            return
        if self.stock.get(sku, 0) < quantity:
            raise StepFailed("out of stock")
        self.stock[sku] -= quantity
        self.reservations[saga_id] = (sku, quantity)

    def release(self, saga_id: str) -> None:
        if self.crash_on_next_release:
            self.crash_on_next_release = False
            raise Crash("the process died while it released the stock")
        if saga_id in self.reservations:
            sku, quantity = self.reservations.pop(saga_id)
            self.stock[sku] += quantity


class FakePayments:
    def __init__(self) -> None:
        self.charges: dict[str, int] = {}
        self.refunded: set[str] = set()
        self.calls = 0
        """How many times `charge` was called."""
        self.decline_next = False
        self.crash_after_next_charge = False

    def charge(self, saga_id: str, cents: int) -> None:
        self.calls += 1
        if saga_id not in self.charges:
            if self.decline_next:
                self.decline_next = False
                raise StepFailed("card declined")
            self.charges[saga_id] = cents
        if self.crash_after_next_charge:
            self.crash_after_next_charge = False
            raise Crash("the process died after the card was charged")

    def refund(self, saga_id: str) -> None:
        if saga_id in self.charges:
            self.refunded.add(saga_id)

    @property
    def captured_cents(self) -> int:
        """The money kept: every charge that was not refunded."""
        return sum(cents for saga, cents in self.charges.items() if saga not in self.refunded)


class FakeShipping:
    """Nobody can deliver to Atlantis."""

    def __init__(self) -> None:
        self.scheduled: dict[str, str] = {}

    def schedule(self, saga_id: str, address: str) -> None:
        if "Atlantis" in address:
            raise StepFailed("undeliverable")
        self.scheduled.setdefault(saga_id, address)
