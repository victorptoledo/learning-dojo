from collections.abc import Callable, Collection
from dataclasses import dataclass

Score = Callable[[list[str]], float]
TINY = 1e-9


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


class _Memory:
    """Calls the score only once for each prompt."""

    def __init__(self, score: Score) -> None:
        self._score = score
        self._known: dict[tuple[str, ...], float] = {}

    def __call__(self, lines: list[str]) -> float:
        key = tuple(lines)
        if key not in self._known:
            self._known[key] = self._score(list(lines))
        return self._known[key]

    @property
    def calls(self) -> int:
        return len(self._known)


def _without(lines: list[str], place: int) -> list[str]:
    return lines[:place] + lines[place + 1 :]


def effects(lines: list[str], score: Score) -> list[Effect]:
    known = _Memory(score)
    whole = known(lines)
    found = [Effect(line, whole - known(_without(lines, i))) for i, line in enumerate(lines)]
    return sorted(found, key=lambda effect: -round(effect.effect, 9))


def shorten(lines: list[str], score: Score, tolerance: float = 0.0, keep: Collection[str] = ()) -> Shortened:
    known = _Memory(score)
    before = after = known(lines)
    left, removed = list(lines), []
    while places := [i for i, line in enumerate(left) if line not in keep]:
        scores = {i: known(_without(left, i)) for i in places}
        best = max(scores.values())
        if best < before - tolerance - TINY:
            break
        # max returns the first of equal ones.
        place = max((i for i in places if scores[i] >= best - TINY), key=lambda i: len(left[i]))
        after = scores[place]
        removed.append(left.pop(place))
    return Shortened(left, removed, before, after, known.calls)
