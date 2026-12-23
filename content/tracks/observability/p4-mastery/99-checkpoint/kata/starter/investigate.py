"""From the evidence of an incident to its report. See README.md."""

FAST_BURN = 14.4


def onset(points, objective, factor=FAST_BURN, need=3):
    """The minute at which the incident began, or None."""
    raise NotImplementedError("todo: write onset")


def budget_spent(points, objective, month_total):
    """The share of the month's error budget that these points spent."""
    raise NotImplementedError("todo: write budget_spent")


def self_times(trace):
    """The seconds each (service, name) spent in its own work."""
    raise NotImplementedError("todo: write self_times")


def culprit(bad, good):
    """The operation whose own time grew most, and by how much."""
    raise NotImplementedError("todo: write culprit")


def suspects(changes, start, window=30):
    """The changes shortly before the start, closest first."""
    raise NotImplementedError("todo: write suspects")


def investigate(evidence, objective):
    """The report of the incident, or None when there was none."""
    raise NotImplementedError("todo: write investigate")
