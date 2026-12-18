"""An incident kit: threat models, risk, timelines, indicator sweeps and a response playbook. See README.md."""

import hashlib
import ipaddress
import re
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


def refang(text):
    text = re.sub(r"(?i)\bhxxp", "http", text)
    for fanged, plain in (
        ("[.]", "."),
        ("(.)", "."),
        ("{.}", "."),
        ("[:]", ":"),
        ("[at]", "@"),
        ("[@]", "@"),
    ):
        text = text.replace(fanged, plain)
    return text


def defang(text):
    return re.sub(r"(?i)^http", "hxxp", text).replace(".", "[.]")


def classify(value):
    if re.fullmatch(r"[0-9a-f]{64}", value):
        return "sha256"
    if re.fullmatch(r"[0-9a-f]{32}", value):
        return "md5"
    try:
        if "/" in value:
            ipaddress.ip_network(value, strict=False)
            return "cidr"
        ipaddress.ip_address(value)
        return "ip"
    except ValueError:
        pass
    if re.match(r"https?://", value):
        return "url"
    if re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,}", value):
        return "domain"
    raise ValueError(f"not an indicator: {value!r}")


def load_iocs(lines):
    iocs = {}
    for raw in lines:
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        value = refang(line).lower()
        iocs.setdefault(classify(value), set()).add(value)
    return iocs


def _domain_hit(query, domains):
    query = query.lower().rstrip(".")
    return next(
        (d for d in sorted(domains) if query == d or query.endswith("." + d)), None
    )


def sweep(iocs, artifacts):
    hits = []
    domains = iocs.get("domain", set())
    networks = [
        ipaddress.ip_network(c, strict=False) for c in sorted(iocs.get("cidr", set()))
    ]
    for row in artifacts.get("dns", []):
        found = _domain_hit(row["query"], domains)
        if found:
            hits.append(
                {
                    "ioc": found,
                    "type": "domain",
                    "artifact": "dns",
                    "host": row["host"],
                    "time": row["time"],
                }
            )
    for row in artifacts.get("net", []):
        dst = row["dst"]
        if dst in iocs.get("ip", set()):
            hits.append(
                {
                    "ioc": dst,
                    "type": "ip",
                    "artifact": "net",
                    "host": row["host"],
                    "time": row["time"],
                }
            )
        else:
            address = ipaddress.ip_address(dst)
            network = next((n for n in networks if address in n), None)
            if network:
                hits.append(
                    {
                        "ioc": str(network),
                        "type": "cidr",
                        "artifact": "net",
                        "host": row["host"],
                        "time": row["time"],
                    }
                )
    for row in artifacts.get("proxy", []):
        url = row["url"].lower()
        if url in iocs.get("url", set()):
            hits.append(
                {
                    "ioc": url,
                    "type": "url",
                    "artifact": "proxy",
                    "host": row["host"],
                    "time": row["time"],
                }
            )
    for row in artifacts.get("files", []):
        for kind in ("sha256", "md5"):
            digest = row.get(kind, "").lower()
            if digest and digest in iocs.get(kind, set()):
                hits.append(
                    {
                        "ioc": digest,
                        "type": kind,
                        "artifact": "files",
                        "host": row["host"],
                        "time": row["time"],
                    }
                )
    return sorted(hits, key=lambda h: (h["time"], h["host"], h["ioc"]))


def affected_hosts(hits):
    return sorted({h["host"] for h in hits})


STATES = ["detected", "triaged", "contained", "eradicated", "recovered", "closed"]
EVIDENCE = {
    "triaged": ("severity", "owner"),
    "contained": ("actions",),
    "eradicated": ("root_cause",),
    "recovered": ("verified_by",),
    "closed": ("lessons",),
}
CONTAIN_WITHIN_HOURS = {"critical": 4, "high": 24, "medium": 72, "low": 168}


class PlaybookError(Exception):
    pass


class Incident:
    def __init__(self, incident_id, opened_at):
        self.id = incident_id
        self.state = "detected"
        self.severity = None
        self.owner = None
        self.history = [("detected", opened_at, None)]

    def advance(self, to, actor, at, evidence=None):
        evidence = evidence or {}
        expected = (
            STATES[STATES.index(self.state) + 1] if self.state != "closed" else None
        )
        if to != expected:
            raise PlaybookError(
                f"from {self.state} the next state is {expected}, not {to}"
            )
        missing = [field for field in EVIDENCE[to] if not evidence.get(field)]
        if missing:
            raise PlaybookError(f"{to} needs {', '.join(missing)}")
        if at < self.history[-1][1]:
            raise PlaybookError("time cannot go backwards")
        if to == "triaged":
            if evidence["severity"] not in CONTAIN_WITHIN_HOURS:
                raise PlaybookError(f"unknown severity {evidence['severity']!r}")
            self.severity = evidence["severity"]
            self.owner = evidence["owner"]
        if (
            to == "closed"
            and self.severity in ("critical", "high")
            and actor == self.owner
        ):
            raise PlaybookError(
                "a critical or high incident is closed by someone other than its owner"
            )
        self.state = to
        self.history.append((to, at, actor))

    def entered(self, state):
        return next((at for name, at, _ in self.history if name == state), None)

    def durations(self):
        """Minutes spent in each state that was left."""
        out = {}
        for (name, start, _), (_, end, _) in zip(
            self.history, self.history[1:], strict=False
        ):
            out[name] = round((end - start).total_seconds() / 60)
        return out

    def containment_breached(self, now):
        """True when containment took, or is taking, longer than the severity allows."""
        if self.severity is None:
            return False
        limit = self.entered("detected") + timedelta(
            hours=CONTAIN_WITHIN_HOURS[self.severity]
        )
        contained = self.entered("contained")
        return (contained or now) > limit
