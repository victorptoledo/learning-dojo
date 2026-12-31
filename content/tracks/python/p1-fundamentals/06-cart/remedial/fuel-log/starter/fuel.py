"""A log of fuel refills with exact amounts."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Refill:
    """One stop at a station; price is the price of one litre."""

    station: str
    litres: Decimal
    price: Decimal

    def __post_init__(self) -> None:
        raise NotImplementedError("todo: validate and normalise the fields")

    @property
    def cost(self) -> Decimal:
        """Litres times price, rounded half up to two places."""
        raise NotImplementedError("todo: compute the cost")


class FuelLog:
    """The refills of one car. (Turn this into a dataclass with a `refills` list.)"""

    def add(self, refill: Refill) -> None:
        """Append a refill."""
        raise NotImplementedError("todo: write add()")

    @property
    def total_cost(self) -> Decimal:
        """The sum of the costs."""
        raise NotImplementedError("todo: write total_cost")

    def __len__(self) -> int:
        raise NotImplementedError("todo: count the refills")

    def __contains__(self, station: object) -> bool:
        raise NotImplementedError("todo: look for the station")
