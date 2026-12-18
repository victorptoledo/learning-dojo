"""Detect and harden: a tamper-evident log, detection rules, SBOM matching, CI and IAM checks. See README.md."""

import hashlib
import hmac
import json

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
