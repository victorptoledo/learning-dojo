"""A log of fuel refills with exact amounts."""

from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def _positive(name: str, value: object) -> Decimal:
    if isinstance(value, float):
        raise TypeError(f"{name} must not be a float")
    number = Decimal(value)
    if number <= 0:
        raise ValueError(f"{name} must be above zero")
    return number


@dataclass(frozen=True)
class Refill:
    """One stop at a station; price is the price of one litre."""

    station: str
    litres: Decimal
    price: Decimal

    def __post_init__(self) -> None:
        station = self.station.strip()
        if not station:
            raise ValueError("station must not be blank")
        # A frozen dataclass refuses plain assignment, even here.
        object.__setattr__(self, "station", station)
        object.__setattr__(self, "litres", _positive("litres", self.litres))
        object.__setattr__(self, "price", _positive("price", self.price))

    @property
    def cost(self) -> Decimal:
        """Litres times price, rounded half up to two places."""
        return (self.litres * self.price).quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass
class FuelLog:
    """The refills of one car."""

    refills: list[Refill] = field(default_factory=list)

    def add(self, refill: Refill) -> None:
        """Append a refill."""
        self.refills.append(refill)

    @property
    def total_cost(self) -> Decimal:
        """The sum of the costs."""
        return sum((refill.cost for refill in self.refills), Decimal("0.00"))

    def __len__(self) -> int:
        return len(self.refills)

    def __contains__(self, station: object) -> bool:
        return any(refill.station == station for refill in self.refills)
