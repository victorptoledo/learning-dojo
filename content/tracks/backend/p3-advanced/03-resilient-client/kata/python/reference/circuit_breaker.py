"""Stops calling a dependency that keeps failing."""

import threading
import time
from collections.abc import Callable
from enum import Enum, auto

from errors import CircuitOpenError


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
        self._lock = threading.Lock()
        self._state = State.CLOSED
        self._failures = 0
        self._opened_at = 0.0
        self._trial_running = False

    @property
    def state(self) -> State:
        """The current state, taking the clock into account."""
        with self._lock:
            return self._current_state()

    def call[T](self, action: Callable[[], T]) -> T:
        """Runs the action, or raises CircuitOpenError without running it."""
        trial = self._admit()
        try:
            result = action()
        except Exception:
            self._record(trial, failed=True)
            raise
        self._record(trial, failed=False)
        return result

    def _current_state(self) -> State:
        if self._state is State.OPEN and self._now() >= self._opened_at + self._open_duration:
            self._state = State.HALF_OPEN
        return self._state

    def _admit(self) -> bool:
        """Whether this call is the trial."""
        with self._lock:
            state = self._current_state()
            if state is State.OPEN or self._trial_running:
                raise CircuitOpenError
            self._trial_running = state is State.HALF_OPEN
            return self._trial_running

    def _record(self, trial: bool, failed: bool) -> None:
        with self._lock:
            if trial:
                self._trial_running = False
            elif self._state is not State.CLOSED:
                return  # a call from before the circuit opened
            self._failures = self._failures + 1 if failed else 0
            if failed and (trial or self._failures >= self._failure_threshold):
                self._state = State.OPEN
                self._opened_at = self._now()
            else:
                self._state = State.CLOSED
