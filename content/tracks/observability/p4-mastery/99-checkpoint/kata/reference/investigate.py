"""From the evidence of an incident to its report. See README.md."""

FAST_BURN = 14.4


def burn(point, objective):
    """The burn rate of a minute, or None when it had no requests."""
    if not point["total"]:
        return None
    return (point["total"] - point["good"]) / point["total"] / (1 - objective)


def onset(points, objective, factor=FAST_BURN, need=3):
    """The minute at which the incident began, or None."""
    first, length = None, 0
    for point in points:
        rate = burn(point, objective)
        if rate is None:
            continue
        if rate <= factor:
            first, length = None, 0
            continue
        if length == 0:
            first = point["minute"]
        length += 1
        if length == need:
            return first
    return None


def budget_spent(points, objective, month_total):
    """The share of the month's error budget that these points spent."""
    failures = sum(point["total"] - point["good"] for point in points)
    return failures / (month_total * (1 - objective))


def covered(parent, children):
    """The time inside `parent` in which at least one child was running."""
    total, reached = 0, parent["start"]
    for child in sorted(children, key=lambda span: span["start"]):
        start = max(child["start"], reached)
        end = min(child["end"], parent["end"])
        if end > start:
            total += end - start
            reached = end
    return total


def self_times(trace):
    """The seconds each (service, name) spent in its own work."""
    children = {}
    for span in trace:
        children.setdefault(span["parent"], []).append(span)
    times = {}
    for span in trace:
        own = span["end"] - span["start"] - covered(span, children.get(span["id"], []))
        operation = (span["service"], span["name"])
        times[operation] = times.get(operation, 0) + own
    return times


def mean_self_times(traces):
    totals = {}
    for trace in traces:
        for operation, seconds in self_times(trace).items():
            totals[operation] = totals.get(operation, 0) + seconds
    return {operation: seconds / len(traces) for operation, seconds in totals.items()}


def culprit(bad, good):
    """The operation whose own time grew most, and by how much."""
    if not bad or not good:
        return None
    slow, normal = mean_self_times(bad), mean_self_times(good)
    growth = {operation: slow[operation] - normal.get(operation, 0) for operation in slow}
    operation = min(growth, key=lambda one: (-growth[one], one), default=None)
    if operation is None or growth[operation] <= 0:
        return None
    return (*operation, growth[operation])


def suspects(changes, start, window=30):
    """The changes shortly before the start, closest first."""
    near = [change for change in changes if start - window <= change["minute"] <= start]
    return sorted(near, key=lambda change: -change["minute"])


def clock(minute):
    return f"{minute // 60:02}:{minute % 60:02}"


def investigate(evidence, objective):
    """The report of the incident, or None when there was none."""
    start = onset(evidence["points"], objective)
    if start is None:
        return None
    during = [point for point in evidence["points"] if point["minute"] >= start]
    minutes = sum((burn(point, objective) or 0) > FAST_BURN for point in during)
    spent = budget_spent(during, objective, evidence["month_total"])
    slowest = culprit(evidence["bad"], evidence["good"])
    changed = [change["what"] for change in suspects(evidence["changes"], start)]

    lines = [
        f"Started at {clock(start)} and lasted {minutes} bad minutes.",
        f"It spent {spent:.0%} of the month's error budget.",
    ]
    if slowest:
        service, name, extra = slowest
        lines.append(f"Slowest part: {service} {name}, +{extra:.2f} s per request.")
    if changed:
        lines.append(f"Changed just before: {'; '.join(changed)}.")
    return {
        "start": start,
        "minutes": minutes,
        "budget_spent": spent,
        "culprit": slowest,
        "suspects": changed,
        "summary": "\n".join(lines),
    }
