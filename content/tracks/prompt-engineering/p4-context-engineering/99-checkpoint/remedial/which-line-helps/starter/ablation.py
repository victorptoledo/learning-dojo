from collections.abc import Callable, Collection
from dataclasses import dataclass

Score = Callable[[list[str]], float]


@dataclass(frozen=True)
class Effect:
    line: str
    effect: float


@dataclass(frozen=True)
class Shortened:
    lines: list[str]
    removed: list[str]
    before: float
    after: float
    calls: int


def effects(lines: list[str], score: Score) -> list[Effect]:
    raise NotImplementedError("todo")


def shorten(lines: list[str], score: Score, tolerance: float = 0.0, keep: Collection[str] = ()) -> Shortened:
    raise NotImplementedError("todo")
