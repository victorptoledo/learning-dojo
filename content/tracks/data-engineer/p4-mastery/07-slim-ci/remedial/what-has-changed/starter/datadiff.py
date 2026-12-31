from dataclasses import dataclass, field
from typing import Any

Row = dict[str, Any]
Key = tuple[Any, ...]


@dataclass
class Diff:
    added: list[Key] = field(default_factory=list)
    removed: list[Key] = field(default_factory=list)
    changed: dict[str, list[Key]] = field(default_factory=dict)
    new_columns: list[str] = field(default_factory=list)
    lost_columns: list[str] = field(default_factory=list)
    same: int = 0


def diff(before: list[Row], after: list[Row], key: list[str], tolerance: float = 0.0) -> Diff:
    raise NotImplementedError("todo")


def report(result: Diff) -> str:
    raise NotImplementedError("todo")
