"""A security lead's kit: vulnerability triage, indicator sweeps, notification clocks, disclosure and metrics. See README.md."""

import statistics
from datetime import timedelta

SLA_DAYS = {"P1": 3, "P2": 14, "P3": 30, "P4": 90}
ORDER = ["P1", "P2", "P3", "P4"]


def priority(finding):
    cvss, epss = finding["cvss"], finding["epss"]
    if not 0 <= cvss <= 10:
        raise ValueError(f"{finding['id']}: cvss {cvss} is not between 0 and 10")
    if not 0 <= epss <= 1:
        raise ValueError(f"{finding['id']}: epss {epss} is not between 0 and 1")
    if not finding["reachable"]:
        return "P4"
    exposed = finding["internet_facing"]
    if finding["kev"] and exposed:
        return "P1"
    if finding["kev"] or epss >= 0.5 or (cvss >= 9 and exposed):
        level = "P2"
    elif cvss >= 7 or epss >= 0.1:
        level = "P3"
    else:
        level = "P4"
    if finding.get("asset_tier") == 1 and level != "P2":
        level = ORDER[ORDER.index(level) - 1]
    return level


def due(finding):
    return finding["found"] + timedelta(days=SLA_DAYS[priority(finding)])


def _exception(finding, exceptions, today):
    granted = exceptions.get(finding["id"])
    if not granted or not granted.get("approved_by") or not granted.get("reason"):
        return None
    return granted if granted["until"] >= today else None


def plan(findings, today, exceptions=None):
    exceptions = exceptions or {}
    rows = []
    for f in findings:
        level, deadline = priority(f), due(f)
        if f.get("fixed"):
            status = "fixed"
        elif granted := _exception(f, exceptions, today):
            status = f"excepted until {granted['until']}"
        elif today > deadline:
            status = f"overdue {(today - deadline).days} days"
        else:
            status = f"due in {(deadline - today).days} days"
        rows.append({"id": f["id"], "priority": level, "due": deadline, "status": status})
    return sorted(rows, key=lambda r: (ORDER.index(r["priority"]), r["due"], r["id"]))


def days_to_fix(findings):
    by_level = {}
    for f in findings:
        if f.get("fixed"):
            by_level.setdefault(priority(f), []).append((f["fixed"] - f["found"]).days)
    return {level: round(statistics.median(days), 1) for level, days in sorted(by_level.items())}
