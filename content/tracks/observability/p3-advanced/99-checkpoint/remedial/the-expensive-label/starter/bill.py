from dataclasses import dataclass

Series = dict[str, str]


@dataclass(frozen=True)
class Label:
    name: str
    values: int
    left: int


@dataclass(frozen=True)
class Saving:
    metric: str
    remove: tuple[str, ...]
    saved: int


def by_metric(series: list[Series]) -> list[tuple[str, int]]:
    raise NotImplementedError("todo")


def labels(series: list[Series], metric: str) -> list[Label]:
    raise NotImplementedError("todo")


def plan(series: list[Series], used: dict[str, set[str]]) -> list[Saving]:
    raise NotImplementedError("todo")


def bill(series: list[Series], used: dict[str, set[str]], price: float) -> tuple[float, float]:
    raise NotImplementedError("todo")
