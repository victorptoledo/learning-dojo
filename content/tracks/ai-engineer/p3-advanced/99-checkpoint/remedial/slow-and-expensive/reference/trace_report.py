from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Span:
    id: str
    parent: str | None
    name: str
    start: float
    end: float
    cost: float = 0.0


class _Tree:
    def __init__(self, spans: list[Span]) -> None:
        self.children: dict[str, list[Span]] = {span.id: [] for span in spans}
        roots = []
        for span in sorted(spans, key=lambda span: (span.start, span.id)):
            if span.parent is None:
                roots.append(span)
            elif span.parent in self.children:
                self.children[span.parent].append(span)
            else:
                raise ValueError(f"unknown parent {span.parent}")
        if len(roots) != 1:
            raise ValueError(f"expected one root, got {len(roots)}")
        self.root = roots[0]

    def walk(self) -> Iterator[tuple[Span, int]]:
        """Every span with its level, a parent before its children."""
        todo = [(self.root, 0)]
        while todo:
            span, level = todo.pop()
            yield span, level
            todo += [(child, level + 1) for child in reversed(self.children[span.id])]

    def total_cost(self) -> dict[str, float]:
        total: dict[str, float] = {}
        for span, _ in reversed(list(self.walk())):
            total[span.id] = span.cost + sum(total[child.id] for child in self.children[span.id])
        return total


def total_cost(spans: list[Span]) -> dict[str, float]:
    return _Tree(spans).total_cost()


def self_time(spans: list[Span]) -> dict[str, float]:
    children = _Tree(spans).children
    result = {}
    for span in spans:
        covered, until = 0.0, span.start
        for child in children[span.id]:
            start, end = max(child.start, until), min(child.end, span.end)
            if end > start:
                covered += end - start
                until = end
        result[span.id] = span.end - span.start - covered
    return result


def critical_path(spans: list[Span]) -> list[str]:
    tree = _Tree(spans)
    path, span = [tree.root.name], tree.root
    while children := tree.children[span.id]:
        # The children are sorted by start and id, and max returns the first of equal ones.
        span = max(children, key=lambda child: child.end)
        path.append(span.name)
    return path


def report(spans: list[Span]) -> str:
    tree = _Tree(spans)
    cost = tree.total_cost()
    return "\n".join(
        f"{'  ' * level}{span.name} {span.end - span.start:.1f}s ${cost[span.id]:.2f}" for span, level in tree.walk()
    )
