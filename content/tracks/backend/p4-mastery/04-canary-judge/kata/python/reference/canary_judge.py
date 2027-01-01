"""Compares a canary with the baseline that ran at the same time."""

import math
from collections.abc import Sequence

from models import Decision, Thresholds, Verdict, Window


def p99(latencies_ms: Sequence[int]) -> int:
    """The 99th percentile by nearest rank, or 0 without values."""
    if not latencies_ms:
        return 0
    rank = math.ceil(len(latencies_ms) * 99 / 100)
    return sorted(latencies_ms)[rank - 1]


def judge(baseline: Window, canary: Window, thresholds: Thresholds) -> Verdict:
    """Whether the canary should go further, and why not."""
    for side in (baseline, canary):
        if not 0 <= side.errors <= side.requests:
            raise ValueError(f"errors must be between 0 and the requests: {side}")
    if min(baseline.requests, canary.requests) < thresholds.min_requests:
        return Verdict(Decision.HOLD, ("not enough traffic",))
    reasons = []
    before, now = (side.errors / side.requests for side in (baseline, canary))
    if now - before > thresholds.max_error_rate_increase:
        reasons.append(f"error rate {now:.2%} vs {before:.2%}")
    before, now = p99(baseline.latencies_ms), p99(canary.latencies_ms)
    if now > before * (1 + thresholds.max_latency_increase):
        reasons.append(f"p99 latency {now} ms vs {before} ms")
    # ... the same for the p99 latency
    return Verdict(Decision.ROLLBACK if reasons else Decision.PROMOTE, tuple(reasons))
