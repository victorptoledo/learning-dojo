from dataclasses import dataclass, field
from typing import Any

Data = dict[str, list[dict[str, Any]]]


@dataclass(frozen=True)
class Table:
    name: str
    key: str
    on_forget: str
    links: dict[str, str] = field(default_factory=dict)
    personal: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Step:
    action: str
    table: str
    key: Any


def plan(tables: list[Table], data: Data, table: str, key: Any) -> list[Step]:
    raise NotImplementedError("todo")


def apply(tables: list[Table], data: Data, steps: list[Step]) -> Data:
    raise NotImplementedError("todo")
