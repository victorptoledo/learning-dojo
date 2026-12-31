from dataclasses import dataclass


@dataclass(frozen=True)
class Kept:
    duration: float
    probability: float
    error: bool = False


def weight(kept: Kept) -> float:
    raise NotImplementedError("todo")


def total(all: list[Kept]) -> float:
    raise NotImplementedError("todo")


def error_ratio(all: list[Kept]) -> float:
    raise NotImplementedError("todo")


def mean(all: list[Kept]) -> float | None:
    raise NotImplementedError("todo")


def percentile(all: list[Kept], p: float) -> float | None:
    raise NotImplementedError("todo")


def error_bar(all: list[Kept]) -> float:
    raise NotImplementedError("todo")


def probability_for(rate: float, budget: float) -> float:
    raise NotImplementedError("todo")


def safe(all: list[Kept], p: float) -> bool:
    raise NotImplementedError("todo")
