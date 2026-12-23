"""A telemetry pipeline that counts first and cuts later. See README.md."""


def span_metrics(spans, bounds):
    """Calls and durations of the SERVER and CONSUMER spans, as series."""
    raise NotImplementedError("todo: write span_metrics")


def aggregate(series, name, drop, how="sum"):
    """Removes labels from a metric and merges the series that become equal."""
    raise NotImplementedError("todo: write aggregate")


def collapse(logs, window, keys=("service", "level", "msg")):
    """Turns repeated events into one line with a count."""
    raise NotImplementedError("todo: write collapse")


def bill(series, logs, spans, prices):
    """What this telemetry costs, per signal and in total."""
    raise NotImplementedError("todo: write bill")


def run(telemetry, plan, prices):
    """Applies the plan, and returns the new telemetry with both bills."""
    raise NotImplementedError("todo: write run")
