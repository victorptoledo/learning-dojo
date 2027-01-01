"""What the three parts read and answer. Written for you."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum, auto


class Decision(Enum):
    PROMOTE = auto()
    HOLD = auto()
    ROLLBACK = auto()


@dataclass(frozen=True, slots=True)
class Window:
    """What one side of the comparison saw during the observation window."""

    requests: int
    errors: int
    latencies_ms: Sequence[int]


@dataclass(frozen=True, slots=True)
class Thresholds:
    """`min_requests` (at least 1) is the traffic each side needs before a decision means anything.
    The error rate may increase by an absolute amount (0.01 is one point), and the p99 latency by
    a fraction of the baseline (0.2 is 20 %)."""

    min_requests: int
    max_error_rate_increase: float
    max_latency_increase: float


@dataclass(frozen=True, slots=True)
class Verdict:
    decision: Decision
    reasons: tuple[str, ...] = ()


class OrderStatus(Enum):
    OPEN = auto()
    CLOSED = auto()
    CANCELLED = auto()


@dataclass(frozen=True, slots=True)
class Order:
    """The order as the new checkout models it."""

    id: str
    customer: str
    status: OrderStatus
    total_cents: int


class LegacyDataError(Exception):
    """The legacy record could not be translated; the message names the field."""
