"""Rate, errors and duration per route, from raw request events. See README.md."""


def parse(lines):
    """The request events in `lines`, and how many lines were not events."""
    raise NotImplementedError("todo: write parse")


def percentile(values, p):
    """The nearest-rank percentile `p` (0 to 100) of `values`."""
    raise NotImplementedError("todo: write percentile")


def red(events, window_seconds):
    """Rate, error ratio, mean, p50 and p99 per route."""
    raise NotImplementedError("todo: write red")


def worst(report, slow_ms):
    """The routes with too many errors or too slow a tail, worst first."""
    raise NotImplementedError("todo: write worst")
