import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Money:
    """A value object: an amount in one currency."""

    cents: int
    currency: str

    def __post_init__(self) -> None:
        if self.cents < 0:
            raise ValueError(f"negative amount {self.cents}")
        if not re.fullmatch("[A-Z]{3}", self.currency):
            raise ValueError(f"bad currency {self.currency}")

    @classmethod
    def zero(cls, currency: str) -> "Money":
        return cls(0, currency)

    def __add__(self, other: "Money") -> "Money":
        if other.currency != self.currency:
            raise ValueError(f"cannot add {other.currency} to {self.currency}")
        return Money(self.cents + other.cents, self.currency)

    def __mul__(self, factor: int) -> "Money":
        return Money(self.cents * factor, self.currency)
