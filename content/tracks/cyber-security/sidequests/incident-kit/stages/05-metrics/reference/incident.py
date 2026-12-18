"""A security lead's kit: vulnerability triage, indicator sweeps, notification clocks, disclosure and metrics. See README.md."""

import ipaddress
import re
import statistics
from datetime import timedelta
from datetime import UTC, datetime, time, timezone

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


EU = {"AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR", "HU", "IE", "IT", "LV", "LT",
      "LU", "MT", "NL", "PL", "PT", "RO", "SK", "SI", "ES", "SE"}
BRASILIA = timezone(timedelta(hours=-3))


def working_days_end(aware_at, days, holidays):
    """The end of the n-th working day after the day of awareness, in Brasilia time, as UTC."""
    day = aware_at.astimezone(BRASILIA).date()
    counted = 0
    while counted < days:
        day += timedelta(days=1)
        if day.weekday() < 5 and day not in holidays:
            counted += 1
    return datetime.combine(day, time(23, 59, 59), BRASILIA).astimezone(UTC)


def deadlines(aware_at, affected, holidays=frozenset()):
    if aware_at.tzinfo is None:
        raise ValueError("aware_at needs a time zone")
    with_data = [a for a in affected if a.get("personal_data")]
    result = {}
    if any(a["country"] in EU for a in with_data):
        result["gdpr"] = (aware_at + timedelta(hours=72)).astimezone(UTC)
    if any(a["country"] == "BR" for a in with_data):
        result["lgpd"] = working_days_end(aware_at, 3, holidays)
    return result


def clock(deadlines_by_regime, now):
    lines = []
    for regime in sorted(deadlines_by_regime):
        left = deadlines_by_regime[regime] - now
        hours = int(abs(left.total_seconds()) // 3600)
        lines.append(f"{regime}: due in {hours}h" if left.total_seconds() >= 0 else f"{regime}: overdue by {hours}h")
    return lines


SECURITY_TXT_FIELDS = {"contact", "expires", "encryption", "acknowledgments", "preferred-languages",
                       "canonical", "policy", "hiring", "csaf"}
ONCE = {"expires", "preferred-languages"}
WEB = {"encryption", "acknowledgments", "canonical", "policy", "hiring", "csaf"}


def parse_security_txt(text, now):
    fields, problems = {}, []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name, sep, value = line.partition(":")
        if not sep or not name.strip() or " " in name.strip():
            problems.append(f"line {number}: not a field")
            continue
        key = name.strip().lower()
        if key in SECURITY_TXT_FIELDS:
            fields.setdefault(key, []).append(value.strip())
    for key in sorted(ONCE):
        if len(fields.get(key, [])) > 1:
            problems.append(f"{key} appears {len(fields[key])} times")
    contacts = fields.get("contact", [])
    if not contacts:
        problems.append("no contact")
    for contact in contacts:
        if not re.match(r"(mailto:|https://|tel:)", contact):
            problems.append(f"contact must be a mailto:, https:// or tel: URI: {contact}")
    for key in sorted(WEB):
        for value in fields.get(key, []):
            if value.startswith("http://"):
                problems.append(f"{key} must use https: {value}")
    if "expires" not in fields:
        problems.append("expires is required")
    else:
        try:
            expires = datetime.fromisoformat(fields["expires"][0])
        except ValueError:
            problems.append(f"expires is not a date: {fields['expires'][0]}")
        else:
            if expires.tzinfo is None:
                problems.append("expires needs a time zone")
            elif expires < now:
                problems.append("expires is in the past")
            elif expires - now > timedelta(days=366):
                problems.append("expires is more than a year away")
    return fields, problems


def publication_date(reported, fix_released=None, embargo_days=90, after_fix_days=30):
    latest = reported + timedelta(days=embargo_days)
    if fix_released is None:
        return latest
    return min(latest, fix_released + timedelta(days=after_fix_days))


def business_days_after(start, days):
    day, counted = start, 0
    while counted < days:
        day += timedelta(days=1)
        if day.weekday() < 5:
            counted += 1
    return day


class Intake:
    """Reports from outside: one case per problem, an acknowledgement within 3 business days, credit to the first."""

    ACK_DAYS = 3

    def __init__(self):
        self.cases = {}
        self.by_key = {}

    @staticmethod
    def key(report):
        location = re.sub(r"[?#].*$", "", report["location"].strip().lower()).rstrip("/")
        return (report["asset"].strip().lower(), report["kind"].strip().lower(), location)

    def receive(self, report, on):
        key = self.key(report)
        if key in self.by_key:
            case = self.cases[self.by_key[key]]
            if report["reporter"] not in case["reporters"]:
                case["reporters"].append(report["reporter"])
            return ("duplicate", case["id"])
        case_id = f"VR-{len(self.cases) + 1:03d}"
        self.cases[case_id] = {"id": case_id, "received": on, "acknowledged": None, "reporters": [report["reporter"]]}
        self.by_key[key] = case_id
        return ("new", case_id)

    def acknowledge(self, case_id, on):
        self.cases[case_id]["acknowledged"] = on

    def late_acknowledgements(self, today):
        late = []
        for case in self.cases.values():
            limit = business_days_after(case["received"], self.ACK_DAYS)
            if case["acknowledged"] is None and today > limit:
                late.append(case["id"])
            elif case["acknowledged"] is not None and case["acknowledged"] > limit:
                late.append(case["id"])
        return sorted(late)

    def credit(self, case_id):
        return self.cases[case_id]["reporters"][0]


CONTROLS = ("owner", "mfa", "secret_scanning")
CSF_FUNCTIONS = {"GV": "Govern", "ID": "Identify", "PR": "Protect", "DE": "Detect", "RS": "Respond", "RC": "Recover"}


def coverage(assets):
    if not assets:
        return {c: 0.0 for c in CONTROLS}
    return {c: round(100 * sum(1 for a in assets if a.get(c)) / len(assets), 1) for c in CONTROLS}


def kev_exposure(findings, assets, today):
    exposed = {a["id"] for a in assets if a.get("internet_facing")}
    rows = [(f["id"], (today - f["found"]).days) for f in findings
            if f["kev"] and not f.get("fixed") and f["asset"] in exposed]
    return sorted(rows, key=lambda r: (-r[1], r[0]))


def csf_gaps(controls):
    covered = {}
    for control in controls:
        for function in control["csf"]:
            if function not in CSF_FUNCTIONS:
                raise ValueError(f"{control['id']}: unknown CSF function {function}")
            covered[function] = covered.get(function, 0) + 1
    return {
        "covered": {CSF_FUNCTIONS[f]: covered[f] for f in CSF_FUNCTIONS if f in covered},
        "gaps": [CSF_FUNCTIONS[f] for f in CSF_FUNCTIONS if f not in covered],
    }


def trend(previous, current):
    """Month over month, in words a board reads: what got better and what got worse."""
    lines = []
    for metric in sorted(set(previous) & set(current)):
        before, now = previous[metric], current[metric]
        if now == before:
            continue
        better = now < before if metric.endswith(("_days", "_open")) else now > before
        lines.append(f"{metric}: {before} -> {now} ({'better' if better else 'worse'})")
    return lines
