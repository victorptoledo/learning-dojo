"""Four memory problems from a sensor service, fixed with what CPython does underneath.

Everything here gives the right answers. The service still runs out of memory: find out why.
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from pathlib import Path


class Reading:
    """One sensor reading. Millions of them live in memory at once, so no per-instance dict."""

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
    readings = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        sensor, ts, value = line.split(",")
        readings.append(Reading(sensor, int(ts), float(value)))
    return iter(readings)


def summarize(path: Path) -> Summary:
    """Count, mean and maximum of the values, in constant memory."""
    readings = list(read_readings(path))
    if not readings:
        return Summary(0, 0.0, 0.0)
    values = [r.value for r in readings]
    return Summary(len(values), sum(values) / len(values), max(values))


class Node:
    """A tree node that knows its parent without keeping it alive."""

    def __init__(self, name: str, parent: Node | None = None) -> None:
        self.name = name
        self.children: list[Node] = []
        self.parent = parent
        if parent is not None:
            parent.children.append(self)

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

    @functools.lru_cache(maxsize=None)
    def price(self, sku: str) -> int:
        return self._lookup(sku)


def global_names(func: Callable[..., object]) -> set[str]:
    """The global (and builtin) names the function's own bytecode loads."""
    raise NotImplementedError("read the bytecode with the dis module")
