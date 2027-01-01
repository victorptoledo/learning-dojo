"""The availability of the accounts API over a sliding window, and its error budget."""

from collections.abc import Callable
from datetime import datetime, timedelta

from models import SloReport

OBJECTIVE = 0.99
"""This share of the requests in the window must be good."""
WINDOW = timedelta(hours=1)
PAGE_BURN_RATE = 14.4
"""Page a human when the budget burns at least this many times faster than the SLO allows."""


class SloTracker:
    def __init__(self, now: Callable[[], datetime]) -> None:
        self._now = now

    def record(self, good: bool) -> None:
        """One finished request: good unless the server failed it."""
        raise NotImplementedError("todo remember the request and its time")

    def report(self) -> SloReport:
        """What the requests in the window say."""
        raise NotImplementedError("todo look at the requests in the window")
