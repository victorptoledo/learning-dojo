"""How often to try, and how long to wait."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """The waits are in seconds; they grow by `multiplier`, up to `max_delay`."""

    max_attempts: int
    initial_delay: float
    multiplier: float
    max_delay: float

    def delay_before(self, attempt: int) -> float:
        """The wait before attempt number `attempt` (2 is the first retry)."""
        if attempt < 2:
            return 0
        return min(self.initial_delay * self.multiplier ** (attempt - 2), self.max_delay)
