"""Rate, errors and duration per route, from raw request events. See README.md."""

import json
import math

FIELDS = ("route", "status", "duration_ms")


def parse(lines):
    """The request events in `lines`, and how many lines were not events."""
    events, skipped = [], 0
    for line in lines:
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            skipped += 1
            continue
        if isinstance(event, dict) and all(field in event for field in FIELDS):
            events.append(event)
        else:
            skipped += 1
    return events, skipped


def percentile(values, p):
    """The nearest-rank percentile `p` (0 to 100) of `values`."""
    if not values:
        raise ValueError("no values")
    if not 0 <= p <= 100:
        raise ValueError("p must be between 0 and 100")
    position = max(1, math.ceil(p / 100 * len(values)))
    return sorted(values)[position - 1]


def red(events, window_seconds):
    """Rate, error ratio, mean, p50 and p99 per route."""
    routes = {}
    for event in events:
        routes.setdefault(event["route"], []).append(event)
    report = {}
    for route, group in routes.items():
        durations = [event["duration_ms"] for event in group]
        failed = sum(event["status"] >= 500 for event in group)
        report[route] = {
            "rate": len(group) / window_seconds,
            "error_ratio": failed / len(group),
            "mean_ms": sum(durations) / len(durations),
            "p50_ms": percentile(durations, 50),
            "p99_ms": percentile(durations, 99),
        }
    return report


def worst(report, slow_ms):
    """The routes with too many errors or too slow a tail, worst first."""
    bad = [
        route
        for route, numbers in report.items()
        if numbers["error_ratio"] > 0.01 or numbers["p99_ms"] > slow_ms
    ]
    return sorted(bad, key=lambda r: (-report[r]["error_ratio"], -report[r]["p99_ms"], r))
