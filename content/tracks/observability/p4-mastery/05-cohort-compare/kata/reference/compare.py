"""What bad events have that good ones do not. See README.md."""

from collections import Counter
from dataclasses import dataclass

THRESHOLD = 0.2


@dataclass(frozen=True)
class Finding:
    key: str
    value: object
    bad_share: float
    good_share: float
    bad_count: int

    @property
    def difference(self):
        return self.bad_share - self.good_share


def label(value, bounds):
    """The value as it is compared: itself, or its bucket."""
    if bounds is None or value is None:
        return value
    if value < bounds[0]:
        return f"<{bounds[0]}"
    for low, high in zip(bounds, bounds[1:]):
        if value < high:
            return f"{low}-{high}"
    return f">={bounds[-1]}"


def compare(events, is_bad, bounds=None, ignore=(), min_bad=5):
    """What stands out among the bad events, most telling first."""
    bounds = bounds or {}
    bad, good = [], []
    for event in events:
        (bad if is_bad(event) else good).append(event)
    if not bad or not good:
        return []

    findings = []
    for key in {key for event in events for key in event} - set(ignore):
        if key not in bounds and len({event.get(key) for event in events}) > len(events) / 2:
            continue  # an identifier: nearly every event has its own
        in_bad = Counter(label(event.get(key), bounds.get(key)) for event in bad)
        in_good = Counter(label(event.get(key), bounds.get(key)) for event in good)
        for value, count in in_bad.items():
            finding = Finding(key, value, count / len(bad), in_good[value] / len(good), count)
            if count >= min_bad and round(finding.difference, 9) > 0:
                findings.append(finding)
    return sorted(findings, key=lambda f: (-round(f.difference, 9), f.key, str(f.value)))


def explain(events, is_bad, **options):
    """The findings that still stand after the earlier ones are removed."""
    bounds = options.get("bounds") or {}
    causes = []
    while True:
        findings = compare(events, is_bad, **options)
        if not findings or findings[0].difference < THRESHOLD:
            return causes
        best = findings[0]
        causes.append(best)
        events = [
            event
            for event in events
            if label(event.get(best.key), bounds.get(best.key)) != best.value
        ]
