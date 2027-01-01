"""The availability of the accounts API over a sliding window, and its error budget."""

import threading
from collections import deque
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
        self._samples: deque[tuple[datetime, bool]] = deque()
        self._lock = threading.Lock()

    def record(self, good: bool) -> None:
        """One finished request: good unless the server failed it."""
        with self._lock:
            self._samples.append((self._now(), good))

    def report(self) -> SloReport:
        """What the requests in the window say."""
        with self._lock:
            cutoff = self._now() - WINDOW
            while self._samples and self._samples[0][0] <= cutoff:
                self._samples.popleft()
            total = len(self._samples)
            good = sum(good for _, good in self._samples)
        burn_rate = (total - good) / total / (1 - OBJECTIVE) if total else 0.0
        return SloReport(
            total=total,
            good=good,
            availability=good / total if total else 1.0,
            burn_rate=burn_rate,
            budget_remaining=1 - burn_rate,
            paging=burn_rate >= PAGE_BURN_RATE,
        )
