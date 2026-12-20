"""Tree of thoughts: parse the model's proposals and judgements, and search with a beam."""

import re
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
    thoughts: list[str] = []
    for line in text.splitlines():
        thought = re.sub(
            r"^\s*(?:[-*•]|\d+[.)]|step\s+\d+:)\s*", "", line, flags=re.IGNORECASE
        ).strip()
        if thought and thought not in thoughts:
            thoughts.append(thought)
        if len(thoughts) == limit:
            break
    return thoughts


def parse_score(text: str) -> float:
    """The judgement as a number from 0 to 1: the last verdict word or the last N/10 score."""
    found = re.findall(
        r"\b(sure|likely|impossible)\b|(\d+(?:\.\d+)?)\s*/\s*10\b", text.lower()
    )
    if not found:
        return 0.0
    word, number = found[-1]
    if word:
        return VERDICTS[word]
    return min(float(number), 10.0) / 10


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
    if depth < 1 or beam_width < 1 or branching < 1:
        raise ValueError("depth, beam_width and branching must be at least 1")
    calls = 0
    beam = [Node((), 1.0)]
    best: Node | None = None
    for _ in range(depth):
        children: list[Node] = []
        for node in beam:
            calls += 1
            for thought in parse_proposals(propose(node.path), branching):
                path = (*node.path, thought)
                calls += 1
                score = parse_score(judge(path))
                if score >= threshold:
                    children.append(Node(path, score))
        if not children:
            break
        children.sort(key=lambda child: -child.score)
        if is_goal is not None:
            goals = [child for child in children if is_goal(child.path)]
            if goals:
                return SearchResult(goals[0], calls, True)
        beam = children[:beam_width]
        if best is None or beam[0].score >= best.score:
            best = beam[0]
    return SearchResult(best, calls, False)
