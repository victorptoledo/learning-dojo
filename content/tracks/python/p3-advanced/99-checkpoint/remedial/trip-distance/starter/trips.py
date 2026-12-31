"""Distances, route planners and shared stops."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Distance:
    """A length in whole metres. (Add the operators from the README.)"""

    metres: int


class Planner(Protocol):
    """Anything that can measure a route."""

    async def distance(self, route: str) -> Distance: ...


async def shortest(route: str, planners: Sequence[Planner]) -> Distance:
    """The shortest distance any planner finds, asking all of them at once."""
    raise NotImplementedError("todo: write shortest()")


def shared_stops(first: Iterable[str], second: Iterable[str]) -> list[str]:
    """The stops of `first` that `second` has too, in order, each once."""
    raise NotImplementedError("todo: write shared_stops()")
