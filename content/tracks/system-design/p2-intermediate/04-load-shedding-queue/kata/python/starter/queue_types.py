from enum import Enum, auto
from typing import NamedTuple


class Priority(Enum):
    """Critical work (checkout, login) is kept; sheddable work (prefetch, batch) goes first."""

    CRITICAL = auto()
    SHEDDABLE = auto()


class QueueStats(NamedTuple):
    """Counters since the queue was created."""

    accepted: int
    rejected: int
    shed: int
    expired: int
    served: int
