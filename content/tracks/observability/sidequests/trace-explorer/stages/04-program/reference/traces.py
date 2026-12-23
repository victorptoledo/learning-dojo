"""Trace explorer: reference for stage 4. See the stage README."""

import argparse
import html
import json
import math
import sys
from collections import Counter
from dataclasses import dataclass, field, replace
from pathlib import Path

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


def service_map(traces):
    """Who calls whom: calls, errors and the 95th percentile of the time in the service called."""
    edges = {}
    for spans in traces:
        known = {span.span_id: span for span in spans}
        for span in spans:
            parent = known.get(span.parent_id)
            if parent and parent.service != span.service:
                edges.setdefault((parent.service, span.service), []).append(span)
    rows = []
    for (caller, called), spans in sorted(edges.items()):
        times = sorted(span.end - span.start for span in spans)
        rows.append(
            {
                "from": caller,
                "to": called,
                "calls": len(spans),
                "errors": sum(span.error for span in spans),
                "p95_ms": round(times[max(1, math.ceil(0.95 * len(times))) - 1] / 1e6, 3),
            }
        )
    return rows


def duration(spans):
    return max(span.end for span in spans) - min(span.start for span in spans)


def search(traces, service=None, name=None, min_ms=0, error=None, where=None):
    """The ids of traces in which one span meets all conditions, slowest trace first."""

    def meets(span):
        return (
            service in (None, span.service)
            and name in (None, span.name)
            and span.end - span.start >= min_ms * 1e6
            and error in (None, span.error)
            and all(key in span.attributes and span.attributes[key] == v for key, v in (where or {}).items())
        )

    found = [trace_id for trace_id, spans in traces.items() if any(meets(span) for span in spans)]
    return sorted(found, key=lambda trace_id: (-duration(traces[trace_id]), trace_id))


WIDTH = 40
PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
  body {{ font: 14px/1.4 system-ui, sans-serif; margin: 2rem; color: #1c2530; background: #fff; }}
  .row {{ display: grid; grid-template-columns: 22rem 1fr 6rem; gap: 1rem; padding: .2rem 0; }}
  .row:nth-child(odd) {{ background: #f4f6f8; }}
  .track {{ position: relative; }}
  .bar {{ position: absolute; top: .2rem; bottom: .2rem; min-width: 2px; background: #5b8def; }}
  .critical {{ background: #1c3f94; }}
  .error .name {{ color: #b3261e; font-weight: 600; }}
  .ms {{ text-align: right; }}
</style>
<h1>{title}</h1>
<p>{summary}. Dark bars show the critical path.</p>
{rows}
</html>
"""


def read(names):
    """The documents in files, whole or one per line, and how many lines were broken."""
    documents, broken = [], 0
    for name in names:
        content = Path(name).read_text(encoding="utf-8")
        try:
            documents.append(json.loads(content))
            continue
        except ValueError:
            pass
        for line in filter(str.strip, content.splitlines()):
            try:
                documents.append(json.loads(line))
            except ValueError:
                broken += 1
    return documents, broken


def bar(span, path, begin, total):
    """The span as WIDTH characters: # on the critical path, - elsewhere."""

    def touches(cell, start, end):
        return start * WIDTH < (cell + 1) * total + begin * WIDTH and end * WIDTH > cell * total + begin * WIDTH

    critical = [(start, end) for one, start, end in path if one is span]
    out = ""
    for cell in range(WIDTH):
        if any(touches(cell, *segment) for segment in critical):
            out += "#"
        else:
            out += "-" if touches(cell, span.start, span.end) else " "
    return out


def waterfall(spans):
    path, begin, total = critical_path(spans), min(span.start for span in spans), duration(spans)
    lines = []
    for depth, span in tree(spans):
        mark = "!" if span.error else " "
        took = f"{(span.end - span.start) / 1e6:9.1f} ms"
        lines.append(f"|{bar(span, path, begin, total)}|{took} {mark} {'  ' * depth}{span.service}: {span.name}")
    return "\n".join(lines)


def page(trace_id, spans):
    path, begin, total = critical_path(spans), min(span.start for span in spans), max(duration(spans), 1)

    def piece(start, end, kind):
        left, width = (start - begin) / total * 100, (end - start) / total * 100
        return f'<span class="{kind}" style="left:{left:.2f}%;width:{width:.2f}%"></span>'

    rows = []
    for depth, span in tree(spans):
        bars = piece(span.start, span.end, "bar")
        bars += "".join(piece(start, end, "bar critical") for one, start, end in path if one is span)
        kind = "row error" if span.error else "row"
        rows.append(
            f'<div class="{kind}" data-span="{html.escape(span.span_id)}">'
            f'<span class="name" style="padding-left:{depth}rem">'
            f"{html.escape(span.service)}: {html.escape(span.name)}</span>"
            f'<span class="track">{bars}</span><span class="ms">{(span.end - span.start) / 1e6:.1f} ms</span></div>'
        )
    summary = f"{len(spans)} spans, {duration(spans) / 1e6:.1f} ms"
    return PAGE.format(title=f"Trace {html.escape(trace_id)}", summary=summary, rows="\n".join(rows))


def pick(traces, prefix):
    """The one trace whose id starts with the prefix."""
    found = [trace_id for trace_id in traces if trace_id.startswith(prefix.lower())]
    if len(found) != 1:
        raise LookupError(f"{len(found)} traces start with {prefix}")
    return found[0]


def pairs(options):
    where = {}
    for option in options:
        key, equals, value = option.partition("=")
        if not equals:
            raise LookupError(f"--where needs key=value, not {option}")
        where[key] = value
    return where


def run(options, traces):
    if options.command == "list":
        wanted = pairs(options.where)
        # Attributes keep their type, so compare what they look like in text.
        texts = {
            name: [replace(s, attributes={k: str(v) for k, v in s.attributes.items()}) for s in spans]
            for name, spans in traces.items()
        }
        error = True if options.error else None
        found = search(texts, options.service, options.name, options.min_ms, error, wanted)
        for trace_id in found:
            spans = traces[trace_id]
            root = tree(spans)[0][1]
            mark = "!" if any(span.error for span in spans) else " "
            took = f"{duration(spans) / 1e6:9.1f} ms"
            print(f"{trace_id} {took} {len(spans):4} spans {mark} {root.service}: {root.name}")
        return 0 if found else 1
    if options.command == "map":
        for edge in service_map(traces.values()):
            numbers = f"{edge['calls']} calls, {edge['errors']} errors, p95 {edge['p95_ms']:.1f} ms"
            print(f"{edge['from']} -> {edge['to']}: {numbers}")
        return 0
    trace_id = pick(traces, options.trace)
    if options.command == "show":
        print(waterfall(traces[trace_id]))
    else:
        Path(options.output).write_text(page(trace_id, traces[trace_id]), encoding="utf-8")
        print(f"wrote {options.output}")
    return 0


def main(arguments=None):
    parser = argparse.ArgumentParser(prog="traces", description="Explore OTLP JSON traces.")
    commands = parser.add_subparsers(dest="command", required=True)
    listing = commands.add_parser("list", help="traces in which one span meets all conditions")
    listing.add_argument("--service")
    listing.add_argument("--name")
    listing.add_argument("--min-ms", type=float, default=0)
    listing.add_argument("--error", action="store_true")
    listing.add_argument("--where", action="append", default=[], metavar="KEY=VALUE")
    commands.add_parser("map", help="which service calls which")
    show = commands.add_parser("show", help="a trace as a waterfall")
    show.add_argument("trace")
    export = commands.add_parser("html", help="a trace as a web page")
    export.add_argument("trace")
    export.add_argument("-o", "--output", default="trace.html")
    for command in commands.choices.values():
        command.add_argument("files", nargs="+")
    options = parser.parse_args(arguments)
    try:
        documents, broken = read(options.files)
        if broken:
            print(f"traces: skipped {broken} broken lines", file=sys.stderr)
        return run(options, load(documents))
    except (OSError, LookupError, UnicodeDecodeError) as error:
        print(f"traces: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
