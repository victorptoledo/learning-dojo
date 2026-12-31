from dataclasses import dataclass


@dataclass(frozen=True)
class Span:
    id: str
    parent: str | None
    name: str
    start: float
    end: float
    cost: float = 0.0


def total_cost(spans: list[Span]) -> dict[str, float]:
    raise NotImplementedError("todo")


def self_time(spans: list[Span]) -> dict[str, float]:
    raise NotImplementedError("todo")


def critical_path(spans: list[Span]) -> list[str]:
    raise NotImplementedError("todo")


def report(spans: list[Span]) -> str:
    raise NotImplementedError("todo")
