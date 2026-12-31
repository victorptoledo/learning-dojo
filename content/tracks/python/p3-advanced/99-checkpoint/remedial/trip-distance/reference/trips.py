"""Distances, route planners and shared stops."""

import asyncio
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from functools import total_ordering
from typing import Protocol


@total_ordering
@dataclass(frozen=True)
class Distance:
    """A length in whole metres."""

    metres: int

    def __add__(self, other: object) -> "Distance":
        if not isinstance(other, Distance):
            return NotImplemented
        return Distance(self.metres + other.metres)

    def __radd__(self, other: object) -> "Distance":
        # sum() starts with 0 + first.
        if type(other) is int and other == 0:
            return self
        return NotImplemented

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Distance):
            return NotImplemented
        return self.metres < other.metres

    def __str__(self) -> str:
        if self.metres < 1000:
            return f"{self.metres} m"
        return f"{self.metres / 1000:.1f} km"


class Planner(Protocol):
    """Anything that can measure a route."""

    async def distance(self, route: str) -> Distance: ...


async def shortest(route: str, planners: Sequence[Planner]) -> Distance:
    """The shortest distance any planner finds, asking all of them at once."""
    answers = await asyncio.gather(
        *(planner.distance(route) for planner in planners), return_exceptions=True
    )
    found = [answer for answer in answers if isinstance(answer, Distance)]
    if not found:
        raise LookupError(f"no planner knows {route!r}")
    return min(found)


def shared_stops(first: Iterable[str], second: Iterable[str]) -> list[str]:
    """The stops of `first` that `second` has too, in order, each once."""
    wanted = set(second)
    return [stop for stop in dict.fromkeys(first) if stop in wanted]
