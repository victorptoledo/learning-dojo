"""A small tracer with W3C trace context. See README.md."""

import re
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field

HEADER = re.compile(r"([0-9a-f]{2})-([0-9a-f]{32})-([0-9a-f]{16})-([0-9a-f]{2})(-.*)?")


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


CURRENT = ContextVar("current_span", default=None)


def parse(header):
    """The Context in a traceparent value, or None when it is not valid."""
    found = HEADER.fullmatch(header)
    if not found:
        return None
    version, trace_id, span_id, flags, more = found.groups()
    if version == "ff" or (version == "00" and more):
        return None
    if not trace_id.strip("0") or not span_id.strip("0"):
        return None
    return Context(trace_id, span_id, bool(int(flags, 16) & 1))


def extract(headers):
    """The Context in a dict of headers, or None."""
    for key, value in headers.items():
        if key.lower() == "traceparent":
            return parse(value)
    return None


def inject(context, headers):
    """Sets the traceparent header."""
    flags = "01" if context.sampled else "00"
    headers["traceparent"] = f"00-{context.trace_id}-{context.span_id}-{flags}"


def current():
    """The current span of this task, or None."""
    return CURRENT.get()


class Tracer:
    def __init__(self, clock, new_id, export):
        self.clock = clock
        self.new_id = new_id
        self.export = export

    @contextmanager
    def span(self, name, kind="INTERNAL", parent=None, links=(), **attributes):
        """A context manager that starts a span and ends it."""
        above = parent or CURRENT.get()
        span = Span(
            name=name,
            kind=kind,
            trace_id=above.trace_id if above else self.new_id(16),
            span_id=self.new_id(8),
            parent_id=above.span_id if above else None,
            sampled=above.sampled if above else True,
            start=self.clock(),
            attributes=attributes,
            links=list(links),
        )
        token = CURRENT.set(span)
        try:
            yield span
        except Exception as problem:
            span.status = "ERROR"
            details = {"type": type(problem).__name__, "message": str(problem)}
            span.events.append(("exception", details))
            raise
        finally:
            CURRENT.reset(token)
            span.end = self.clock()
            if span.sampled:
                self.export(span)
