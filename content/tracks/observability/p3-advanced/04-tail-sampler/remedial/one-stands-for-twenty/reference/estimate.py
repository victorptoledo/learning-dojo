import math
from dataclasses import dataclass

TINY = 1e-9
ENOUGH = 10


@dataclass(frozen=True)
class Kept:
    duration: float
    probability: float
    error: bool = False


def weight(kept: Kept) -> float:
    if not 0 < kept.probability <= 1:
        raise ValueError(f"the probability is {kept.probability}")
    return 1 / kept.probability


def total(all: list[Kept]) -> float:
    return math.fsum(weight(kept) for kept in all)


def error_ratio(all: list[Kept]) -> float:
    return total([kept for kept in all if kept.error]) / total(all) if all else 0.0


def mean(all: list[Kept]) -> float | None:
    return math.fsum(kept.duration * weight(kept) for kept in all) / total(all) if all else None


def percentile(all: list[Kept], p: float) -> float | None:
    wanted = total(all) * p / 100
    seen = 0.0
    result = None
    for kept in sorted(all, key=lambda kept: kept.duration):
        seen += weight(kept)
        result = kept.duration
        if seen >= wanted - TINY:
            break
    return result


def error_bar(all: list[Kept]) -> float:
    return math.sqrt(math.fsum((1 - kept.probability) / kept.probability**2 for kept in all))


def probability_for(rate: float, budget: float) -> float:
    return min(1.0, budget / rate) if rate > 0 else 1.0


def safe(all: list[Kept], p: float) -> bool:
    border = percentile(all, p)
    return border is not None and sum(kept.duration >= border for kept in all) >= ENOUGH
