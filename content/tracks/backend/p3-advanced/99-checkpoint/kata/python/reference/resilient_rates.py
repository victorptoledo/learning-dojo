"""Asks the rates service, and survives it."""

from collections.abc import Callable
from decimal import Decimal

from database import Database
from errors import rates_unavailable
from models import RateQuote
from rate_provider import RateProvider, TransientError
from resilience import CircuitBreaker, CircuitOpenError, RetryPolicy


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
        if source == target:
            return RateQuote(Decimal(1), stale=False)
        pair = f"{source}:{target}"
        try:
            rate = self._fetch(source, target)
        except (TransientError, CircuitOpenError):
            last = self._database.last_rate(pair)
            if last is None:
                raise rates_unavailable(self._breaker.open_duration) from None
            return RateQuote(last, stale=True)
        self._database.save_rate(pair, rate)
        return RateQuote(rate, stale=False)

    def _fetch(self, source: str, target: str) -> Decimal:
        """Retries timeouts; an open circuit or an unknown currency ends it at once."""
        attempt = 1
        while True:
            try:
                return self._breaker.call(lambda: self._provider.rate(source, target))
            except TransientError:
                if attempt == self._retry.max_attempts:
                    raise
            attempt += 1
            self._sleep(self._retry.delay_before(attempt))
