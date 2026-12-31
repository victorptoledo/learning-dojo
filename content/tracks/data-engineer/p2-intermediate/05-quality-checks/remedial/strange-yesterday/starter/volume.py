from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Range:
    low: float
    high: float


@dataclass(frozen=True)
class Finding:
    day: date
    status: str
    text: str


def expected(counts: dict[date, int], day: date, weeks: int = 4) -> Range | None:
    raise NotImplementedError("todo")


def check(counts: dict[date, int], day: date, weeks: int = 4) -> Finding:
    raise NotImplementedError("todo")


def bad_days(counts: dict[date, int], first: date, last: date, weeks: int = 4) -> list[Finding]:
    raise NotImplementedError("todo")
