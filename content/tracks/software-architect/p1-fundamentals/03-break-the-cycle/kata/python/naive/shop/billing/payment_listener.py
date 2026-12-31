from typing import Protocol


class PaymentListener(Protocol):
    """A port: billing announces a paid invoice without knowing who listens."""

    def invoice_paid(self, order_id: str) -> None: ...
