"""The answer of the rate limiter. Written for you."""

from dataclasses import dataclass
from datetime import timedelta


@dataclass(frozen=True, slots=True)
class Decision:
    """Allowed or not, what is left, and when to retry (zero when allowed)."""

    allowed: bool
    remaining: int
    retry_after: timedelta
