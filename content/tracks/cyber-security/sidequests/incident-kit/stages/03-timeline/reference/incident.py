"""An incident kit: threat models, risk, timelines, indicator sweeps and a response playbook. See README.md."""

import hashlib
from datetime import UTC, datetime, timedelta, timezone

CATEGORIES = {
    "S": "Spoofing",
    "T": "Tampering",
    "R": "Repudiation",
    "I": "Information disclosure",
    "D": "Denial of service",
    "E": "Elevation of privilege",
}
PER_ELEMENT = {
    "external": "SR",
    "process": "STRIDE",
    "store": "TID",
    "log": "TRID",
    "flow": "TID",
}


def _zone(model, element):
    for name, members in model.get("boundaries", {}).items():
        if element in members:
            return name
    return None


def threats(model):
    """STRIDE per element: every element, and every flow that crosses a trust boundary."""
    elements = model.get("elements", {})
    out = []
    for name, kind in elements.items():
        if kind not in PER_ELEMENT or kind == "flow":
            raise ValueError(f"{name}: unknown kind {kind!r}")
        out += [
            {"id": f"{name}:{c}", "element": name, "category": CATEGORIES[c]}
            for c in PER_ELEMENT[kind]
        ]
    for flow in model.get("flows", []):
        for end in (flow["from"], flow["to"]):
            if end not in elements:
                raise ValueError(f"{flow['name']}: unknown element {end!r}")
        if _zone(model, flow["from"]) != _zone(model, flow["to"]):
            out += [
                {
                    "id": f"{flow['name']}:{c}",
                    "element": flow["name"],
                    "category": CATEGORIES[c],
                }
                for c in "TID"
            ]
    return out


def open_threats(model, mitigations):
    return [t for t in threats(model) if not mitigations.get(t["id"])]


SLA_DAYS = {"critical": 7, "high": 30, "medium": 90, "low": 180}


def rating(score):
    if score >= 20:
        return "critical"
    if score >= 10:
        return "high"
    if score >= 5:
        return "medium"
    return "low"


def risk(likelihood, impact):
    if not (1 <= likelihood <= 5 and 1 <= impact <= 5):
        raise ValueError("likelihood and impact go from 1 to 5")
    score = likelihood * impact
    return score, rating(score)


def residual(score, effectiveness):
    if not 0 <= effectiveness <= 1:
        raise ValueError("effectiveness goes from 0 to 1")
    return round(score * (1 - effectiveness))


def due_date(found, severity):
    return found + timedelta(days=SLA_DAYS[severity])


def overdue(findings, today):
    """(id, days late) of the open findings past their due date, most late first."""
    late = []
    for f in findings:
        if f.get("fixed") is not None:
            continue
        days = (today - due_date(f["found"], f["severity"])).days
        if days > 0:
            late.append((f["id"], days))
    return sorted(late, key=lambda x: (-x[1], x[0]))


def mean_time_to_remediate(findings):
    """Mean days from found to fixed, per severity, over the fixed findings, 1 decimal."""
    days = {}
    for f in findings:
        if f.get("fixed") is not None:
            days.setdefault(f["severity"], []).append((f["fixed"] - f["found"]).days)
    return {s: round(sum(d) / len(d), 1) for s, d in days.items()}


def to_utc(stamp, source):
    """A source's timestamp as true UTC: naive times are in the source's UTC offset, and its clock skew is removed."""
    when = datetime.fromisoformat(stamp)
    if when.tzinfo is None:
        when = when.replace(
            tzinfo=timezone(timedelta(hours=source.get("utc_offset", 0)))
        )
    return (when - timedelta(seconds=source.get("skew", 0))).astimezone(UTC)


def timeline(events, sources):
    seen, rows = set(), []
    for event in events:
        if event["source"] not in sources:
            raise ValueError(f"unknown source {event['source']!r}")
        when = to_utc(event["time"], sources[event["source"]])
        row = (when.strftime("%Y-%m-%dT%H:%M:%SZ"), event["source"], event["message"])
        if row not in seen:
            seen.add(row)
            rows.append(row)
    return sorted(rows)


def response_metrics(phases):
    """Minutes from compromise to detection, detection to containment, containment to recovery."""

    def at(name):
        return datetime.fromisoformat(phases[name])

    def minutes(a, b):
        if a not in phases or b not in phases:
            return None
        return round((at(b) - at(a)).total_seconds() / 60)

    return {
        "time_to_detect": minutes("compromise", "detected"),
        "time_to_contain": minutes("detected", "contained"),
        "time_to_recover": minutes("contained", "recovered"),
    }


def custody(data, collected_by, at):
    return {
        "sha256": hashlib.sha256(data).hexdigest(),
        "size": len(data),
        "collected_by": collected_by,
        "at": at,
    }


def verify_custody(record, data):
    return record["sha256"] == hashlib.sha256(data).hexdigest() and record[
        "size"
    ] == len(data)
