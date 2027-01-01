import signal
from contextlib import contextmanager

import pytest


@contextmanager
def time_limit(seconds: float):
    """Fails the test, without waiting for the end, when the block takes longer than this."""

    def stop(_signal, _frame):
        pytest.fail(f"still running after {seconds} s: is this algorithm fast enough?")

    signal.signal(signal.SIGALRM, stop)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
