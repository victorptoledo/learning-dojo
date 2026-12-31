from dataclasses import dataclass, field

from orders.customer import Customer
from orders.order_line import OrderLine


@dataclass
class Order:
    """An order. Everything is public; the rules are somewhere else."""

    id: str
    customer: Customer
    currency: str
    status: str = "DRAFT"
    lines: list[OrderLine] = field(default_factory=list)
    total_cents: int = 0
