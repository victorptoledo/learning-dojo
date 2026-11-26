from errors import IllegalTransition


class Order:
    """An order and its life cycle: created, paid, shipped, delivered, or cancelled. The status
    is a string, every method re-checks it, and the fields that only make sense in one status
    (the tracking number, the refund) sit next to each other whether they apply or not."""

    def __init__(self, order_id: str, total_cents: int) -> None:
        self.order_id = order_id
        self.total_cents = total_cents
        self.status = "CREATED"
        self.tracking_number: str | None = None
        self.cancel_reason: str | None = None
        self.refunded_cents = 0

    def pay(self) -> None:
        if self.status != "CREATED":
            raise IllegalTransition(f"cannot pay an order that is {self.status.lower()}")
        self.status = "PAID"

    def ship(self, tracking: str | None) -> None:
        if self.status != "PAID":
            raise IllegalTransition(f"cannot ship an order that is {self.status.lower()}")
        if tracking is None or not tracking.strip():
            raise ValueError("a shipment needs a tracking number")
        self.tracking_number = tracking
        self.status = "SHIPPED"

    def deliver(self) -> None:
        if self.status != "SHIPPED":
            raise IllegalTransition(f"cannot deliver an order that is {self.status.lower()}")
        self.status = "DELIVERED"

    def cancel(self, reason: str) -> None:
        if self.status == "CREATED":
            self.refunded_cents = 0
        elif self.status == "PAID":
            self.refunded_cents = self.total_cents
        else:
            raise IllegalTransition(f"cannot cancel an order that is {self.status.lower()}")
        self.cancel_reason = reason
        self.status = "CANCELLED"

    def describe(self) -> str:
        if self.status == "CREATED":
            return f"{self.order_id}: created"
        elif self.status == "PAID":
            return f"{self.order_id}: paid {money(self.total_cents)}"
        elif self.status == "SHIPPED":
            return f"{self.order_id}: shipped with {self.tracking_number}"
        elif self.status == "DELIVERED":
            return f"{self.order_id}: delivered with {self.tracking_number}"
        return f"{self.order_id}: cancelled ({self.cancel_reason}), refunded {money(self.refunded_cents)}"


def money(cents: int) -> str:
    return f"{cents // 100}.{cents % 100:02d}"
