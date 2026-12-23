"""Explore traces in OTLP JSON files, without a server. See README.md."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Span:
    trace_id: str
    span_id: str
    parent_id: str | None
    service: str
    name: str
    kind: str
    start: int
    end: int
    error: bool = False
    attributes: dict = field(default_factory=dict)


def load(documents):
    """The spans of OTLP JSON documents, per trace id, sorted by start."""
    raise NotImplementedError("todo: write load")


def tree(spans):
    """(depth, span) for every span, parents before their children."""
    raise NotImplementedError("todo: write tree")
