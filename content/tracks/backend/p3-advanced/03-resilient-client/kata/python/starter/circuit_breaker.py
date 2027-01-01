"""Stops calling a dependency that keeps failing."""

import time
from collections.abc import Callable
from enum import Enum, auto


class State(Enum):
    CLOSED = auto()
    OPEN = auto()
    HALF_OPEN = auto()


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int,
        open_duration: float,
        now: Callable[[], float] = time.monotonic,
    ) -> None:
        self._failure_threshold = failure_threshold
        self._open_duration = open_duration
        self._now = now

    @property
    def state(self) -> State:
        """The current state, taking the clock into account."""
        raise NotImplementedError("todo return the current state")

    def call[T](self, action: Callable[[], T]) -> T:
        """Runs the action, or raises CircuitOpenError without running it."""
        raise NotImplementedError("todo run the action through the state machine")
