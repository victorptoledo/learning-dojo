"""Detect and harden: a tamper-evident log, detection rules, SBOM matching, CI and IAM checks. See README.md."""

import hashlib
import hmac
import json
import re
from collections import deque

GENESIS = "0" * 64


def canonical(record):
    return json.dumps(
        record, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode()


def link(prev, record):
    return hashlib.sha256(prev.encode() + canonical(record)).hexdigest()


class AuditLog:
    """Every entry carries the hash of the one before: changing any entry breaks every later link."""

    def __init__(self, key):
        self.key = key
        self.entries = []

    def append(self, record):
        prev = self.entries[-1]["hash"] if self.entries else GENESIS
        entry = {
            "index": len(self.entries),
            "prev": prev,
            "hash": link(prev, record),
            "record": record,
        }
        self.entries.append(entry)
        return entry

    def checkpoint(self):
        if not self.entries:
            raise ValueError("nothing to checkpoint")
        last = self.entries[-1]
        return {
            "index": last["index"],
            "hash": last["hash"],
            "mac": mac(self.key, last["index"], last["hash"]),
        }


def mac(key, index, digest):
    return hmac.new(key, f"{index}:{digest}".encode(), hashlib.sha256).hexdigest()


def verify(entries, checkpoint=None, key=None):
    """(True, None, None), or (False, index of the first bad entry, reason)."""
    prev = GENESIS
    for i, entry in enumerate(entries):
        if entry.get("index") != i:
            return False, i, "index"
        if entry.get("prev") != prev:
            return False, i, "prev"
        if entry.get("hash") != link(prev, entry.get("record")):
            return False, i, "hash"
        prev = entry["hash"]
    if checkpoint is not None:
        if not hmac.compare_digest(
            checkpoint["mac"], mac(key, checkpoint["index"], checkpoint["hash"])
        ):
            return False, checkpoint["index"], "checkpoint"
        if checkpoint["index"] >= len(entries):
            return False, len(entries), "truncated"
        if entries[checkpoint["index"]]["hash"] != checkpoint["hash"]:
            return False, checkpoint["index"], "checkpoint"
    return True, None, None


def _value_matches(actual, expected, modifier):
    if isinstance(expected, list):
        return any(_value_matches(actual, e, modifier) for e in expected)
    if modifier == "re":
        return isinstance(actual, str) and re.search(expected, actual) is not None
    if isinstance(actual, str) and isinstance(expected, str):
        a, e = actual.casefold(), expected.casefold()
        if modifier == "contains":
            return e in a
        if modifier == "startswith":
            return a.startswith(e)
        if modifier == "endswith":
            return a.endswith(e)
        if modifier is None:
            return a == e
        raise ValueError(f"unknown modifier {modifier!r}")
    if modifier is not None:
        return False
    return actual == expected


def matches(selection, event):
    """Every field of the selection matches (a list is any of its values)."""
    for field, expected in selection.items():
        name, _, modifier = field.partition("|")
        if name not in event:
            return False
        if not _value_matches(event[name], expected, modifier or None):
            return False
    return True


def run_rules(rules, events):
    alerts = []
    windows = {}
    for event in sorted(events, key=lambda e: e["time"]):
        for rule in rules:
            if not matches(rule["selection"], event):
                continue
            if "filter" in rule and matches(rule["filter"], event):
                continue
            count = rule.get("count")
            if count is None:
                alerts.append(
                    {
                        "rule": rule["id"],
                        "level": rule["level"],
                        "time": event["time"],
                        "key": None,
                        "events": 1,
                    }
                )
                continue
            key = event.get(count["by"])
            window = windows.setdefault((rule["id"], key), deque())
            window.append(event["time"])
            while window[0] <= event["time"] - count["within"]:
                window.popleft()
            if len(window) >= count["at_least"]:
                alerts.append(
                    {
                        "rule": rule["id"],
                        "level": rule["level"],
                        "time": event["time"],
                        "key": key,
                        "events": len(window),
                    }
                )
                window.clear()
    return sorted(alerts, key=lambda a: (a["time"], a["rule"]))


SEVERITY = {"critical": 0, "high": 1, "medium": 2, "low": 3}
VERSION = re.compile(
    r"^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$"
)


def parse_version(text):
    """A key that sorts like semantic versions: pre-releases before the release, build metadata ignored."""
    m = VERSION.match(text.strip())
    if not m:
        raise ValueError(f"not a version: {text!r}")
    major, minor, patch, pre = m.groups()
    if pre is None:
        tail = (1,)
    else:
        tail = (
            0,
            *((0, int(p), "") if p.isdigit() else (1, 0, p) for p in pre.split(".")),
        )
    return (int(major), int(minor), int(patch), tail)


def in_range(version, spec):
    """`>=1.2.0,<1.2.7` (all must hold), several of those joined by `||` (any may hold)."""
    v = parse_version(version)
    ops = {
        ">=": lambda a, b: a >= b,
        "<=": lambda a, b: a <= b,
        ">": lambda a, b: a > b,
        "<": lambda a, b: a < b,
        "==": lambda a, b: a == b,
    }
    for alternative in spec.split("||"):
        ok = True
        for part in alternative.split(","):
            part = part.strip()
            op = next(o for o in (">=", "<=", "==", ">", "<") if part.startswith(o))
            if not ops[op](v, parse_version(part[len(op) :])):
                ok = False
                break
        if ok:
            return True
    return False


def normalize_name(ecosystem, name):
    if ecosystem == "pypi":
        return re.sub(r"[-_.]+", "-", name).lower()
    return name


def parse_purl(purl):
    """("npm", "lodash", "4.17.20") from pkg:npm/lodash@4.17.20; scoped names keep their scope."""
    if not purl.startswith("pkg:"):
        raise ValueError(f"not a purl: {purl!r}")
    rest = purl[4:].split("?", 1)[0]
    ecosystem, _, path = rest.partition("/")
    name, _, version = path.rpartition("@")
    return ecosystem, name.replace("%40", "@"), version


def scan(sbom, advisories):
    findings = []
    for component in sbom.get("components", []):
        ecosystem, name, version = parse_purl(component["purl"])
        for advisory in advisories:
            if advisory["ecosystem"] != ecosystem:
                continue
            if normalize_name(ecosystem, advisory["package"]) != normalize_name(
                ecosystem, name
            ):
                continue
            if in_range(version, advisory["affected"]):
                findings.append(
                    {
                        "component": name,
                        "version": version,
                        "advisory": advisory["id"],
                        "severity": advisory["severity"],
                        "fixed": advisory.get("fixed"),
                    }
                )
    return sorted(
        findings, key=lambda f: (SEVERITY[f["severity"]], f["component"], f["advisory"])
    )


def summary(findings):
    counts = {level: 0 for level in SEVERITY}
    for finding in findings:
        counts[finding["severity"]] += 1
    return counts


SHA = re.compile(r"^[0-9a-f]{40}$")
UNTRUSTED = re.compile(
    r"\$\{\{\s*github\.(?:event\.(?:issue\.(?:title|body)|pull_request\.(?:title|body|head\.ref)"
    r"|comment\.body|review\.body|head_commit\.message)|head_ref)\s*\}\}"
)


def check_workflow(workflow):
    findings = []
    if "permissions" not in workflow:
        findings.append({"rule": "default-permissions", "where": "permissions"})
    elif workflow["permissions"] == "write-all":
        findings.append({"rule": "write-all-permissions", "where": "permissions"})
    triggers = workflow.get("on", {})
    if isinstance(triggers, str):
        triggers = {triggers: None}
    elif isinstance(triggers, list):
        triggers = dict.fromkeys(triggers)
    target = "pull_request_target" in triggers
    for job_name, job in workflow.get("jobs", {}).items():
        if job.get("permissions") == "write-all":
            findings.append(
                {
                    "rule": "write-all-permissions",
                    "where": f"jobs.{job_name}.permissions",
                }
            )
        for i, step in enumerate(job.get("steps", [])):
            where = f"jobs.{job_name}.steps[{i}]"
            uses = step.get("uses")
            if uses and not uses.startswith(("./", "docker://")):
                ref = uses.rpartition("@")[2] if "@" in uses else ""
                if not SHA.match(ref):
                    findings.append({"rule": "unpinned-action", "where": where})
                if target and uses.split("@")[0] == "actions/checkout":
                    ref_input = str(step.get("with", {}).get("ref", ""))
                    if "github.event.pull_request.head" in ref_input:
                        findings.append({"rule": "pwn-request", "where": where})
            if "run" in step and UNTRUSTED.search(step["run"]):
                findings.append({"rule": "script-injection", "where": where})
    return sorted(findings, key=lambda f: (f["where"], f["rule"]))


def _as_list(value):
    return value if isinstance(value, list) else [value]


def check_iam(policy):
    findings = []
    for i, statement in enumerate(_as_list(policy.get("Statement", []))):
        if statement.get("Effect") != "Allow":
            continue
        where = f"Statement[{i}]"
        if "NotAction" in statement:
            findings.append({"rule": "not-action", "where": where})
        actions = [a.lower() for a in _as_list(statement.get("Action", []))]
        resources = _as_list(statement.get("Resource", []))
        if "*" in actions and "*" in resources:
            findings.append({"rule": "admin", "where": where})
        elif any(a.endswith(":*") for a in actions) or ("*" in actions):
            findings.append({"rule": "wildcard-action", "where": where})
        if any(a in ("iam:passrole", "iam:*") for a in actions) and "*" in resources:
            findings.append({"rule": "pass-role-any", "where": where})
    return sorted(findings, key=lambda f: (f["where"], f["rule"]))
