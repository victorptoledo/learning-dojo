import math
from itertools import pairwise

Sample = tuple[float, float]


def _used(samples: list[Sample], start: float, end: float) -> list[Sample]:
    return [sample for sample in samples if start < sample[0] <= end]


def increase(samples: list[Sample], start: float, end: float) -> float | None:
    used = _used(samples, start, end)
    if len(used) < 2:
        return None
    return sum(b - a if b >= a else b for (_, a), (_, b) in pairwise(used))


def rate(samples: list[Sample], start: float, end: float) -> float | None:
    grown = increase(samples, start, end)
    if grown is None:
        return None
    used = _used(samples, start, end)
    return grown / (used[-1][0] - used[0][0])


def total_rate(series: list[list[Sample]], start: float, end: float) -> float:
    rates = [rate(samples, start, end) for samples in series]
    return sum(value for value in rates if value is not None)


def quantile(q: float, buckets: dict[float, float]) -> float | None:
    if not 0 < q <= 1:
        raise ValueError(f"q is {q}")
    if math.inf not in buckets:
        raise ValueError("there is no bucket for infinity")
    everything = buckets[math.inf]
    if everything == 0:
        return None
    place = q * everything
    lower, before = 0.0, 0.0
    for border, count in sorted(buckets.items()):
        if count >= place:
            if border == math.inf:
                return lower
            return lower + (border - lower) * (place - before) / (count - before)
        lower, before = border, count
    return lower
