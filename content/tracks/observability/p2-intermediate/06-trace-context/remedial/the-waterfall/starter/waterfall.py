from dataclasses import dataclass


@dataclass(frozen=True)
class Span:
    id: str
    parent: str | None
    name: str
    start: int
    end: int
    error: bool = False


def draw(spans: list[Span], width: int = 20) -> str:
    raise NotImplementedError("todo")


def own_time(spans: list[Span], id: str) -> int:
    raise NotImplementedError("todo")
