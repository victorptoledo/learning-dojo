"""Asks the rates service, and survives it."""

from collections.abc import Callable

from database import Database
from models import RateQuote
from rate_provider import RateProvider
from resilience import CircuitBreaker, RetryPolicy


class ResilientRates:
    def __init__(
        self,
        provider: RateProvider,
        retry: RetryPolicy,
        breaker: CircuitBreaker,
        sleep: Callable[[float], None],
        database: Database,
    ) -> None:
        self._provider = provider
        self._retry = retry
        self._breaker = breaker
        self._sleep = sleep
        self._database = database

    def rate(self, source: str, target: str) -> RateQuote:
        """The current rate, or the last known one while the service cannot answer."""
        raise NotImplementedError(
            "todo retry through the breaker, and fall back on the last known rate"
        )
