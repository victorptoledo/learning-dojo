from dataclasses import dataclass


@dataclass(frozen=True)
class InvoiceRequest:
    """What billing needs to write an invoice, in billing's own words."""

    order_id: str
    customer: str
    net_cents: int
