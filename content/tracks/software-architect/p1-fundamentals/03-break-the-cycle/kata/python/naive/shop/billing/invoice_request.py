from dataclasses import dataclass

from shop.orders.order import Order


@dataclass(frozen=True)
class InvoiceRequest:
    """What billing needs to write an invoice."""

    order_id: str
    customer: str
    net_cents: int

    @classmethod
    def of(cls, order: Order) -> "InvoiceRequest":
        net = sum(line.quantity * line.unit_price_cents for line in order.lines)
        return cls(order.id, order.customer, net)
