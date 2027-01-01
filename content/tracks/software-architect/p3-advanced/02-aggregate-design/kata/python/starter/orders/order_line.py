from dataclasses import dataclass


@dataclass
class OrderLine:
    sku: str
    quantity: int
    unit_price_cents: int
