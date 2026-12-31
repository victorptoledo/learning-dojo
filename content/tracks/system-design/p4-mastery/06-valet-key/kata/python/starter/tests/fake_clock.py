from datetime import UTC, datetime, timedelta


class FakeClock:
    """A clock the tests move by hand: call it to read the time."""

    def __init__(self) -> None:
        self._now = datetime(2026, 11, 14, 10, tzinfo=UTC)

    def __call__(self) -> datetime:
        return self._now

    def advance(self, **duration: float) -> None:
        self._now += timedelta(**duration)
