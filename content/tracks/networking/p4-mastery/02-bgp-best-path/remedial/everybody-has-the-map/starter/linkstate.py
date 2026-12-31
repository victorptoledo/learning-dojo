from dataclasses import dataclass

Map = dict[str, dict[str, int]]


@dataclass(frozen=True)
class Way:
    cost: int
    via: tuple[str, ...]


def links(says: Map) -> Map:
    raise NotImplementedError("todo")


def table(says: Map, me: str) -> dict[str, Way]:
    raise NotImplementedError("todo")


def overloaded(says: Map, router: str) -> Map:
    raise NotImplementedError("todo")


def changes(before: Map, after: Map, me: str) -> list[str]:
    raise NotImplementedError("todo")
