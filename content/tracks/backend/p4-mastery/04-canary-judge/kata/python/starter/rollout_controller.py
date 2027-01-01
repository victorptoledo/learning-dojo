"""Walks a progressive rollout step by step, driven by the verdicts on the canary."""

from collections.abc import Iterable

from models import Verdict


class RolloutController:
    def __init__(self, steps: Iterable[int]) -> None:
        raise NotImplementedError("todo check the plan and keep a copy of it")

    @property
    def percent(self) -> int:
        """How much of the traffic the new release gets."""
        raise NotImplementedError("todo return the current step, 0 at the start")

    @property
    def finished(self) -> bool:
        raise NotImplementedError("todo say if the rollout is at 100")

    def apply(self, verdict: Verdict) -> int:
        """Moves as the verdict says, and returns the new percentage."""
        raise NotImplementedError("todo promote, hold or roll back")

    def reset(self) -> None:
        """A new release starts from zero."""
        raise NotImplementedError("todo start again from zero")
