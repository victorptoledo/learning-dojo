from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Sale:
    """One line of the till: a product sold on a day, for an amount in cents."""

    product: str
    day: date
    cents: int
