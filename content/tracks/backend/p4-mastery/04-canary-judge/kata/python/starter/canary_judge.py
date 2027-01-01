"""Compares a canary with the baseline that ran at the same time."""

from collections.abc import Sequence

from models import Thresholds, Verdict, Window


def p99(latencies_ms: Sequence[int]) -> int:
    """The 99th percentile by nearest rank, or 0 without values."""
    raise NotImplementedError("todo sort a copy and take the nearest rank")


def judge(baseline: Window, canary: Window, thresholds: Thresholds) -> Verdict:
    """Whether the canary should go further, and why not."""
    raise NotImplementedError("todo follow the five rules in the README, in order")
