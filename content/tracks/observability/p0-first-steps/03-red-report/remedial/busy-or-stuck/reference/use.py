from dataclasses import dataclass
from itertools import pairwise
from statistics import fmean

ORDER = ("failing", "full", "blocked", "bursts")


@dataclass(frozen=True)
class Reading:
    time: float
    busy: float
    waiting: int
    errors: int = 0


@dataclass(frozen=True)
class Use:
    average: float
    peak: float
    waiting: float
    errors: float


def use(readings: list[Reading], size: int) -> Use:
    if len(readings) < 2:
        raise ValueError("one reading says nothing about time")
    for a, b in pairwise(readings):
        if b.time <= a.time or b.busy < a.busy or b.errors < a.errors:
            raise ValueError(f"the reading at {b.time} goes backwards")

    def share(a: Reading, b: Reading) -> float:
        return (b.busy - a.busy) / (b.time - a.time) / size

    first, last = readings[0], readings[-1]
    return Use(
        average=share(first, last),
        peak=max(share(a, b) for a, b in pairwise(readings)),
        waiting=fmean(reading.waiting for reading in readings),
        errors=(last.errors - first.errors) / (last.time - first.time) * 60,
    )


def verdict(use: Use) -> str:
    if use.errors > 0:
        return "failing"
    if use.average >= 0.9 and use.waiting > 0:
        return "full"
    if use.average < 0.5 and use.waiting >= 1:
        return "blocked"
    if use.peak >= 0.9 and use.waiting > 0:
        return "bursts"
    return "fine"


def report(resources: dict[str, tuple[list[Reading], int]]) -> list[str]:
    found = []
    for name, (readings, size) in resources.items():
        numbers = use(readings, size)
        result = verdict(numbers)
        if result != "fine":
            line = f"{name}: {result} ({numbers.average:.0%} busy, {numbers.waiting:.1f} waiting)"
            found.append((ORDER.index(result), name, line))
    return [line for _, _, line in sorted(found)]
