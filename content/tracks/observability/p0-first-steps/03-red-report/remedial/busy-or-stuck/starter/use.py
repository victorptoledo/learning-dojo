from dataclasses import dataclass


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
    raise NotImplementedError("todo")


def verdict(use: Use) -> str:
    raise NotImplementedError("todo")


def report(resources: dict[str, tuple[list[Reading], int]]) -> list[str]:
    raise NotImplementedError("todo")
