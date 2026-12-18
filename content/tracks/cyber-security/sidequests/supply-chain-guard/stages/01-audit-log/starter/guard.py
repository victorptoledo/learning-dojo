"""Detect and harden: a tamper-evident log, detection rules, SBOM matching, CI and IAM checks. See README.md."""

GENESIS = "0" * 64


def canonical(record):
    raise NotImplementedError("todo: write canonical")


def link(prev, record):
    raise NotImplementedError("todo: write link")


class AuditLog:
    def __init__(self, key):
        raise NotImplementedError("todo: start an empty log")

    def append(self, record):
        raise NotImplementedError("todo: write append")

    def checkpoint(self):
        raise NotImplementedError("todo: write checkpoint")


def mac(key, index, digest):
    raise NotImplementedError("todo: write mac")


def verify(entries, checkpoint=None, key=None):
    raise NotImplementedError("todo: write verify")
