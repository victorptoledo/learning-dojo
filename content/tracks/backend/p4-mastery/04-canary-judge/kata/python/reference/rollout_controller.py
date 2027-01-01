"""Walks a progressive rollout step by step, driven by the verdicts on the canary."""

import itertools
from collections.abc import Iterable

from models import Decision, Verdict


class RolloutController:
    def __init__(self, steps: Iterable[int]) -> None:
        self._steps = tuple(steps)
        increasing = all(a < b for a, b in itertools.pairwise((0, *self._steps)))
        if not increasing or not self._steps or self._steps[-1] != 100:
            raise ValueError(f"the steps must increase from 1 or more up to 100: {self._steps}")
        self.reset()

    @property
    def percent(self) -> int:
        """How much of the traffic the new release gets."""
        return self._steps[self._index] if self._index >= 0 else 0

    @property
    def finished(self) -> bool:
        return self.percent == 100

    def apply(self, verdict: Verdict) -> int:
        """Moves as the verdict says, and returns the new percentage."""
        match verdict.decision:
            case Decision.PROMOTE if self._rolled_back:
                raise RuntimeError("rolled back: reset before promoting again")
            case Decision.PROMOTE:
                self._index = min(self._index + 1, len(self._steps) - 1)
            case Decision.ROLLBACK:
                self._index = -1
                self._rolled_back = True
        return self.percent

    def reset(self) -> None:
        """A new release starts from zero."""
        self._index = -1
        self._rolled_back = False
