"""A telemetry pipeline that counts first and cuts later. See README.md."""

import json

PREFIX = "traces_span_metrics"
COUNTED_KINDS = ("SERVER", "CONSUMER")
MERGE = {"sum": sum, "max": max, "min": min}


def span_metrics(spans, bounds):
    """Calls and durations of the SERVER and CONSUMER spans, as series."""
    groups = {}
    for span in spans:
        if span["kind"] in COUNTED_KINDS:
            key = (span["service"], span["name"], span["status"])
            groups.setdefault(key, []).append(span["duration"])
    series = []
    for (service, span_name, status), durations in groups.items():
        labels = {"service": service, "span_name": span_name, "status": status}
        series.append(sample(f"{PREFIX}_calls_total", labels, len(durations)))
        series.append(sample(f"{PREFIX}_duration_seconds_sum", labels, sum(durations)))
        for bound in [*bounds, float("inf")]:
            le = "+Inf" if bound == float("inf") else str(bound)
            count = sum(duration <= bound for duration in durations)
            name = f"{PREFIX}_duration_seconds_bucket"
            series.append(sample(name, {**labels, "le": le}, count))
    return sorted(series, key=identity)


def sample(name, labels, value):
    return {"name": name, "labels": labels, "value": value}


def identity(series):
    return series["name"], sorted(series["labels"].items())


def aggregate(series, name, drop, how="sum"):
    """Removes labels from a metric and merges the series that become equal."""
    if how not in MERGE:
        raise ValueError(f"cannot merge with {how!r}")
    out, groups = [], {}
    for one in series:
        if one["name"] != name:
            out.append(one)
            continue
        labels = {key: value for key, value in one["labels"].items() if key not in drop}
        key = tuple(sorted(labels.items()))
        if key not in groups:
            merged = sample(name, labels, None)
            groups[key] = (merged, [])
            out.append(merged)
        groups[key][1].append(one["value"])
    for merged, values in groups.values():
        merged["value"] = MERGE[how](values)
    return out


def collapse(logs, window, keys=("service", "level", "msg")):
    """Turns repeated events into one line with a count."""
    out, open_lines = [], {}
    for event in logs:
        if event["level"] == "error":
            out.append(event)
            continue
        key = tuple(event.get(name) for name in keys)
        line = open_lines.get(key)
        if line is not None and event["ts"] - line["ts"] < window:
            line["count"] += 1
            line["last_ts"] = event["ts"]
        else:
            line = {**event, "count": 1, "last_ts": event["ts"]}
            open_lines[key] = line
            out.append(line)
    return out


def size(event):
    return len(json.dumps(event, ensure_ascii=False).encode()) + 1


def bill(series, logs, spans, prices):
    """What this telemetry costs, per signal and in total."""
    costs = {
        "metrics": len(series) * prices["series"],
        "logs": sum(map(size, logs)) / 10**9 * prices["log_gb"],
        "traces": len(spans) / 10**6 * prices["span_million"],
    }
    return {**costs, "total": sum(costs.values())}


def run(telemetry, plan, prices):
    """Applies the plan, and returns the new telemetry with both bills."""
    series = telemetry["series"]
    for name, drop, how in plan["aggregate"]:
        series = aggregate(series, name, drop, how)
    # Counted before sampling, so the dashboards see every request.
    series = [*series, *span_metrics(telemetry["spans"], plan["bounds"])]

    traces = {}
    for span in telemetry["spans"]:
        traces.setdefault(span["trace_id"], []).append(span)
    kept = {trace_id for trace_id, spans in traces.items() if plan["keep_trace"](spans)}
    spans = [span for span in telemetry["spans"] if span["trace_id"] in kept]

    wanted = [log for log in telemetry["logs"] if log["level"] == "error" or not plan["drop_logs"](log)]
    logs = collapse(wanted, plan["log_window"])
    return {
        "telemetry": {"series": series, "logs": logs, "spans": spans},
        "before": bill(telemetry["series"], telemetry["logs"], telemetry["spans"], prices),
        "after": bill(series, logs, spans, prices),
    }
