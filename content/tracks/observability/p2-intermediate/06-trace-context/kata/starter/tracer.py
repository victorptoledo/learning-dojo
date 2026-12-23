"""A small tracer with W3C trace context. See README.md."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Context:
    trace_id: str
    span_id: str
    sampled: bool


@dataclass
class Span:
    name: str
    kind: str
    trace_id: str
    span_id: str
    parent_id: str | None
    sampled: bool
    start: float
    end: float | None = None
    attributes: dict = field(default_factory=dict)
    events: list = field(default_factory=list)
    links: list = field(default_factory=list)
    status: str = "UNSET"


def parse(header):
    """The Context in a traceparent value, or None when it is not valid."""
    raise NotImplementedError("todo: write parse")


def extract(headers):
    """The Context in a dict of headers, or None."""
    raise NotImplementedError("todo: write extract")


def inject(context, headers):
    """Sets the traceparent header."""
    raise NotImplementedError("todo: write inject")


def current():
    """The current span of this task, or None."""
    raise NotImplementedError("todo: write current")


class Tracer:
    def __init__(self, clock, new_id, export):
        self.clock = clock
        self.new_id = new_id
        self.export = export

    def span(self, name, kind="INTERNAL", parent=None, links=(), **attributes):
        """A context manager that starts a span and ends it."""
        raise NotImplementedError("todo: write span")
