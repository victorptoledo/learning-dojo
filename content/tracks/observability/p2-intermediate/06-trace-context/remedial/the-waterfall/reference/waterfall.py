from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Span:
    id: str
    parent: str | None
    name: str
    start: int
    end: int
    error: bool = False


def _rows(spans: list[Span]) -> Iterator[tuple[str, Span]]:
    """The text of the first column and the span, in the order of the picture."""
    ids = {span.id for span in spans}
    children: defaultdict[str | None, list[Span]] = defaultdict(list)
    for span in sorted(spans, key=lambda span: (span.start, span.name, span.id)):
        children[span.parent if span.parent in ids else None].append(span)

    def below(parent: str | None, level: int) -> Iterator[tuple[str, Span]]:
        for span in children[parent]:
            lost = "? " if parent is None and span.parent is not None else ""
            yield "  " * level + lost + span.name, span
            yield from below(span.id, level + 1)

    yield from below(None, 0)


def draw(spans: list[Span], width: int = 20) -> str:
    if not spans:
        return ""
    first = min(span.start for span in spans)
    length = max(span.end for span in spans) - first or 1

    def bar(span: Span) -> str:
        begin = min((span.start - first) * width // length, width - 1)
        # Turning around twice rounds up.
        end = max(-(-(span.end - first) * width // length), begin + 1)
        return "·" * begin + "█" * (end - begin) + "·" * (width - end)

    rows = list(_rows(spans))
    names = max(len(name) for name, _ in rows)
    numbers = max(len(str(span.end - span.start)) for _, span in rows)
    return "\n".join(
        f"{name:<{names}}  {bar(span)}  {span.end - span.start:>{numbers}} ms{' !' if span.error else ''}"
        for name, span in rows
    )


def own_time(spans: list[Span], id: str) -> int:
    parent = {span.id: span for span in spans}[id]
    own = parent.end - parent.start
    covered = parent.start
    for child in sorted((span for span in spans if span.parent == id), key=lambda span: span.start):
        begin, end = max(child.start, covered), min(child.end, parent.end)
        if end > begin:
            own -= end - begin
            covered = end
    return own
