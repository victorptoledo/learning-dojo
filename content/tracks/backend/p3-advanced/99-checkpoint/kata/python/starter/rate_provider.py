"""The exchange-rates service, a remote dependency. Written for you."""

from decimal import Decimal
from typing import Protocol


class TransientError(Exception):
    """A failure worth retrying: a timeout, a dropped connection, a 503."""


class UnknownCurrencyError(Exception):
    """The service does not know this pair: the request is wrong, and retrying will not help."""

    def __init__(self, source: str, target: str) -> None:
        super().__init__(f"no rate from {source} to {target}")


class RateProvider(Protocol):
    def rate(self, source: str, target: str) -> Decimal:
        """How many `target` one `source` buys. Raises TransientError or UnknownCurrencyError."""
        ...


class FakeRates:
    """Fixed rates, and it can be told to time out or go down."""

    def __init__(self) -> None:
        self.rates = {
            "USD:EUR": Decimal("0.9137"),
            "USD:GBP": Decimal("0.7854"),
            "EUR:USD": Decimal("1.0945"),
        }
        self.failures_left = 0
        """This many calls time out."""
        self.down = False
        """While true, every call fails."""
        self.calls = 0
        """How many times the service was called."""

    def rate(self, source: str, target: str) -> Decimal:
        self.calls += 1
        if self.down:
            raise TransientError("rates service unavailable")
        if self.failures_left > 0:
            self.failures_left -= 1
            raise TransientError("rates service timed out")
        rate = self.rates.get(f"{source}:{target}")
        if rate is None:
            raise UnknownCurrencyError(source, target)
        return rate
