"""Tree of thoughts: parse the model's proposals and judgements, and search with a beam."""

from collections.abc import Callable
from dataclasses import dataclass

Path = tuple[str, ...]

VERDICTS = {"sure": 1.0, "likely": 0.5, "impossible": 0.0}


@dataclass(frozen=True)
class Node:
    path: Path
    score: float


@dataclass(frozen=True)
class SearchResult:
    best: Node | None
    calls: int
    solved: bool


def parse_proposals(text: str, limit: int) -> list[str]:
    """Up to `limit` distinct thoughts, one per non-empty line, without list markers."""
    raise NotImplementedError("todo: write parse_proposals()")


def parse_score(text: str) -> float:
    """The judgement as a number from 0 to 1: the last verdict word or the last N/10 score."""
    raise NotImplementedError("todo: write parse_score()")


def beam_search(
    propose: Callable[[Path], str],
    judge: Callable[[Path], str],
    *,
    depth: int,
    beam_width: int,
    branching: int,
    threshold: float = 0.0,
    is_goal: Callable[[Path], bool] | None = None,
) -> SearchResult:
    """Breadth-first tree of thoughts with a beam; see the README for the rules."""
    raise NotImplementedError("todo: write beam_search()")
