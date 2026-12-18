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
