"""Four memory problems from a sensor service, fixed with what CPython does underneath."""

from __future__ import annotations

import dis
import weakref
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path


class Reading:
    """One sensor reading. Millions of them live in memory at once, so no per-instance dict."""

    __slots__ = ("sensor", "ts", "value")

    def __init__(self, sensor: str, ts: int, value: float) -> None:
        self.sensor = sensor
        self.ts = ts
        self.value = value


@dataclass(frozen=True, slots=True)
class Summary:
    count: int
    mean: float
    maximum: float


def read_readings(path: Path) -> Iterator[Reading]:
    """Yields the readings of a `sensor,ts,value` file one at a time; blank lines are skipped."""
    with path.open(encoding="utf-8") as lines:
        for line in lines:
            line = line.strip()
            if not line:
                continue
            sensor, ts, value = line.split(",")
            yield Reading(sensor, int(ts), float(value))


def summarize(path: Path) -> Summary:
    """Count, mean and maximum of the values, in constant memory."""
    count = 0
    total = 0.0
    maximum = float("-inf")
    for reading in read_readings(path):
        count += 1
        total += reading.value
        maximum = max(maximum, reading.value)
    if count == 0:
        return Summary(0, 0.0, 0.0)
    return Summary(count, total / count, maximum)


class Node:
    """A tree node that knows its parent without keeping it alive."""

    def __init__(self, name: str, parent: Node | None = None) -> None:
        self.name = name
        self.children: list[Node] = []
        self._parent: weakref.ref[Node] | None = None
        if parent is not None:
            self._parent = weakref.ref(parent)
            parent.children.append(self)

    @property
    def parent(self) -> Node | None:
        return self._parent() if self._parent is not None else None

    def path(self) -> str:
        parts = []
        node: Node | None = self
        while node is not None:
            parts.append(node.name)
            node = node.parent
        return "/".join(reversed(parts))


class PriceService:
    """Looks prices up once per SKU and caches them for the life of the service."""

    def __init__(self, lookup: Callable[[str], int]) -> None:
        self._lookup = lookup
        self._cache: dict[str, int] = {}

    def price(self, sku: str) -> int:
        if sku not in self._cache:
            self._cache[sku] = self._lookup(sku)
        return self._cache[sku]


def global_names(func: Callable[..., object]) -> set[str]:
    """The global (and builtin) names the function's own bytecode loads."""
    return {
        instruction.argval
        for instruction in dis.get_instructions(func)
        if instruction.opname == "LOAD_GLOBAL"
    }
