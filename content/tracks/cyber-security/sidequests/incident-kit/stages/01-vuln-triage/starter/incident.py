"""A security lead's kit: vulnerability triage, indicator sweeps, notification clocks, disclosure and metrics. See README.md."""

SLA_DAYS = {"P1": 3, "P2": 14, "P3": 30, "P4": 90}
ORDER = ["P1", "P2", "P3", "P4"]


def priority(finding):
    raise NotImplementedError("todo: write priority")


def due(finding):
    raise NotImplementedError("todo: write due")


def plan(findings, today, exceptions=None):
    raise NotImplementedError("todo: write plan")


def days_to_fix(findings):
    raise NotImplementedError("todo: write days_to_fix")
