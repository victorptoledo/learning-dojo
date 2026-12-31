from collections.abc import Hashable, Iterable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Change:
    op: str
    table: str
    key: Hashable | None
    row: dict[str, Any] | None
    position: int


class Replica:
    def __init__(self) -> None:
        self.position = 0

    def apply(self, changes: Iterable[Change]) -> int:
        raise NotImplementedError("todo")

    def rows(self, table: str) -> dict[Hashable, dict[str, Any]]:
        raise NotImplementedError("todo")

    def forget(self, before: int) -> int:
        raise NotImplementedError("todo")
