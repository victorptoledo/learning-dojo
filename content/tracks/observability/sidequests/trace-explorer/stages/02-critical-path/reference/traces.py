"""Trace explorer: reference for stage 2. See the stage README."""

from collections import Counter
from dataclasses import dataclass, field

KINDS = ["internal", "internal", "server", "client", "producer", "consumer"]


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


def decode(value):
    """An OTLP value such as {"intValue": "5"} as a Python value."""
    if "intValue" in value:
        return int(value["intValue"])
    if "doubleValue" in value:
        return float(value["doubleValue"])
    if "arrayValue" in value:
        return [decode(item) for item in value["arrayValue"].get("values", [])]
    if "kvlistValue" in value:
        return attributes(value["kvlistValue"].get("values", []))
    return next(iter(value.values()), None)


def attributes(pairs):
    return {pair["key"]: decode(pair.get("value", {})) for pair in pairs}


def load(documents):
    """The spans of OTLP JSON documents, per trace id, sorted by start."""
    traces = {}
    for document in documents:
        for resource in document.get("resourceSpans", []):
            about = attributes(resource.get("resource", {}).get("attributes", []))
            service = about.get("service.name", "unknown_service")
            for scope in resource.get("scopeSpans", []):
                for raw in scope.get("spans", []):
                    span = Span(
                        trace_id=raw["traceId"].lower(),
                        span_id=raw["spanId"].lower(),
                        parent_id=raw.get("parentSpanId", "").lower() or None,
                        service=service,
                        name=raw.get("name", ""),
                        kind=KINDS[raw.get("kind", 0)],
                        start=int(raw["startTimeUnixNano"]),
                        end=int(raw["endTimeUnixNano"]),
                        error=raw.get("status", {}).get("code") == 2,
                        attributes=attributes(raw.get("attributes", [])),
                    )
                    traces.setdefault(span.trace_id, {}).setdefault(span.span_id, span)
    return {name: in_order(spans.values()) for name, spans in traces.items()}


def in_order(spans):
    return sorted(spans, key=lambda span: (span.start, span.span_id))


def children_of(spans):
    """The children of every span id; the roots are under None."""
    known = {span.span_id for span in spans}
    children = {}
    for span in in_order(spans):
        parent = span.parent_id if span.parent_id in known else None
        children.setdefault(parent, []).append(span)
    return children


def tree(spans):
    """(depth, span) for every span, parents before their children."""
    children, out = children_of(spans), []
    waiting = [(0, span) for span in reversed(children.get(None, []))]
    while waiting:
        depth, span = waiting.pop()
        out.append((depth, span))
        waiting += [(depth + 1, child) for child in reversed(children.get(span.span_id, []))]
    return out


def critical_path(spans):
    """(span, start, end) of the work that decided how long the trace took, in order of time."""
    children = children_of(spans)
    root = max(children.get(None, []), key=lambda span: span.end - span.start, default=None)
    if root is None:
        return []
    segments, waiting = [], [(root, root.start)]
    while waiting:
        span, low = waiting.pop()
        moment = span.end
        candidates = [child for child in children.get(span.span_id, []) if child.end <= span.end]
        for child in sorted(candidates, key=lambda child: (child.end, child.span_id), reverse=True):
            if child.end > moment or child.end <= low or child.start == child.end:
                continue
            segments.append((span, child.end, moment))
            begin = max(child.start, low)
            waiting.append((child, begin))
            moment = begin
        segments.append((span, low, moment))
    segments = [segment for segment in segments if segment[2] > segment[1]]
    return sorted(segments, key=lambda segment: segment[1])


def blame(traces):
    """How much of the critical paths each operation is responsible for, largest first."""
    totals = Counter()
    for spans in traces:
        for span, start, end in critical_path(spans):
            totals[(span.service, span.name)] += end - start
    everything = totals.total()
    rows = [
        {"service": service, "name": name, "ms": round(time / 1e6, 3), "share": round(time / everything, 3)}
        for (service, name), time in totals.items()
    ]
    return sorted(rows, key=lambda row: (-row["ms"], row["service"], row["name"]))
