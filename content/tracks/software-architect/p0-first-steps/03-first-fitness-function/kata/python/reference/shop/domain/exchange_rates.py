from decimal import Decimal
from typing import Protocol


class ExchangeRates(Protocol):
    """A port: what the domain needs to know about currencies, in its own words."""

    def to_euro(self, currency: str) -> Decimal:
        """How many euros one unit of `currency` is worth."""
        ...
