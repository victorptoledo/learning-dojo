"""What is being bought, and by whom. Written for you."""

from dataclasses import dataclass
from enum import Enum, auto


class Tier(Enum):
    STANDARD = auto()
    GOLD = auto()


@dataclass(frozen=True, slots=True)
class Line:
    sku: str
    unit_cents: int
    quantity: int
