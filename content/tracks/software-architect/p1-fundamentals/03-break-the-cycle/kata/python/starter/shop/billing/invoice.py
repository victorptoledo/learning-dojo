from dataclasses import dataclass


@dataclass(frozen=True)
class Invoice:
    """An invoice for one order. Do not change it."""

    id: str
    order_id: str
    customer: str
    net_cents: int
    vat_cents: int

    @property
    def total_cents(self) -> int:
        return self.net_cents + self.vat_cents
