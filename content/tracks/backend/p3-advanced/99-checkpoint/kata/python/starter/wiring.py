"""Connects the parts of one instance of the API. Written for you."""

import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta

from account_service import AccountService
from api import create_app
from database import Database
from entry_search import EntrySearch
from fastapi import FastAPI
from rate_provider import RateProvider
from resilience import CircuitBreaker, RetryPolicy
from resilient_rates import ResilientRates
from slo import SloTracker


def build(
    database: Database,
    provider: RateProvider,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
    sleep: Callable[[float], None] = time.sleep,
) -> FastAPI:
    retry = RetryPolicy(max_attempts=3, initial_delay=0.1, multiplier=2, max_delay=1)
    breaker = CircuitBreaker(failure_threshold=5, open_duration=timedelta(seconds=30), now=now)
    rates = ResilientRates(provider, retry, breaker, sleep, database)
    return create_app(AccountService(database, EntrySearch(database), rates), SloTracker(now))
