from collections import defaultdict
from collections.abc import Hashable, Iterable
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Change:
    op: str
    table: str
    key: Hashable | None
    row: dict[str, Any] | None
    position: int


@dataclass
class _Table:
    emptied: int = 0
    # The last change of each key. A deleted key stays here with None as its row.
    last: dict[Hashable, Change] = field(default_factory=dict)


class Replica:
    def __init__(self) -> None:
        self.position = 0
        self._tables: defaultdict[str, _Table] = defaultdict(_Table)
        self._forgotten = 0

    def apply(self, changes: Iterable[Change]) -> int:
        return sum(self._apply(change) for change in changes)

    def _apply(self, change: Change) -> bool:
        self.position = max(self.position, change.position)
        table = self._tables[change.table]
        if change.position < self._forgotten or change.position <= table.emptied:
            return False
        if change.op == "t":
            table.emptied = change.position
            table.last = {key: last for key, last in table.last.items() if last.position > change.position}
            return True
        known = table.last.get(change.key)
        if known and known.position >= change.position:
            return False
        table.last[change.key] = change
        return True

    def rows(self, table: str) -> dict[Hashable, dict[str, Any]]:
        if table not in self._tables:
            return {}
        return {key: deepcopy(change.row) for key, change in self._tables[table].last.items() if change.row is not None}

    def forget(self, before: int) -> int:
        self._forgotten = max(self._forgotten, before)
        removed = 0
        for table in self._tables.values():
            old = [key for key, change in table.last.items() if change.row is None and change.position < before]
            for key in old:
                del table.last[key]
            removed += len(old)
        return removed
