from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class QuoteRequest:
    """What is being quoted. Every field is keyword-only, so no value can land in the wrong
    slot: Python's keyword arguments do the builder's job."""

    customer: str
    product: str
    quantity: int = 1
    unit_cents: int = 0
    vip: bool = False
    coupon: str | None = None
    express: bool = False

    def __post_init__(self) -> None:
        if not self.customer.strip():
            raise ValueError("customer is required")
        if not self.product.strip():
            raise ValueError("product is required")
        if self.quantity < 1:
            raise ValueError("quantity must be at least 1")
        if self.unit_cents < 0:
            raise ValueError("unit price cannot be negative")
