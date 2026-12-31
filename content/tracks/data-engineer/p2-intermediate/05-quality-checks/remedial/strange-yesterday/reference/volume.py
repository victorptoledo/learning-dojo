from dataclasses import dataclass
from datetime import date, timedelta
from statistics import median

MIN_HISTORY = 3


@dataclass(frozen=True)
class Range:
    low: float
    high: float


@dataclass(frozen=True)
class Finding:
    day: date
    status: str
    text: str


def expected(counts: dict[date, int], day: date, weeks: int = 4) -> Range | None:
    days = [day - timedelta(weeks=week) for week in range(1, weeks + 1)]
    history = [counts[d] for d in days if d in counts]
    if len(history) < MIN_HISTORY:
        return None
    middle = median(history)
    spread = median(abs(count - middle) for count in history)
    width = max(1.5 * spread, 0.05 * middle, 1)
    return Range(max(0, middle - 3 * width), middle + 3 * width)


def check(counts: dict[date, int], day: date, weeks: int = 4) -> Finding:
    normal = expected(counts, day, weeks)
    if normal is None:
        return Finding(day, "unknown", "not enough history")
    hint = f"expected {round(normal.low)} to {round(normal.high)}"
    count = counts.get(day)
    if count is None or (count == 0 and normal.low > 0):
        return Finding(day, "missing", f"no rows, {hint}")
    if count < normal.low:
        return Finding(day, "low", f"{count} rows, {hint}")
    if count > normal.high:
        return Finding(day, "high", f"{count} rows, {hint}")
    return Finding(day, "ok", f"{count} rows")


def bad_days(counts: dict[date, int], first: date, last: date, weeks: int = 4) -> list[Finding]:
    trusted = dict(counts)
    findings = []
    for i in range((last - first).days + 1):
        finding = check(trusted, first + timedelta(days=i), weeks)
        if finding.status in ("missing", "low", "high"):
            findings.append(finding)
            trusted.pop(finding.day, None)
    return findings
