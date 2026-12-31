import time
from collections.abc import Callable
from dataclasses import dataclass


class TryLater(Exception):
    def __init__(self, seconds: float) -> None:
        super().__init__(f"try again in {seconds:.1f} seconds")
        self.seconds = seconds


@dataclass(eq=False)
class Ticket:
    """Add what you need."""

    team: str


class Shares:
    def __init__(self, limits: dict[str, int], now: Callable[[], float] = time.monotonic) -> None:
        raise NotImplementedError("todo")

    def reserve(self, team: str, input_tokens: int, max_output: int) -> Ticket:
        raise NotImplementedError("todo")

    def settle(self, ticket: Ticket, output_tokens: int) -> None:
        raise NotImplementedError("todo")

    def cancel(self, ticket: Ticket) -> None:
        raise NotImplementedError("todo")

    def left(self, team: str) -> int:
        raise NotImplementedError("todo")
