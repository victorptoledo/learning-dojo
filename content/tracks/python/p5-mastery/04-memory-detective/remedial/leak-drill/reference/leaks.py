"""Three small parts of a program that uses too much memory."""

import weakref
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class Listener(Protocol):
    """Anything that wants to hear about messages."""

    def notify(self, message: str) -> None: ...


@dataclass(slots=True)
class Point:
    """A position on a map."""

    x: float
    y: float


def longest_line(path: Path) -> int:
    """The length of the longest line, without its newline."""
    with path.open(encoding="utf-8") as lines:
        return max((len(line.rstrip("\n")) for line in lines), default=0)


class Bus:
    """Sends each message to every listener."""

    def __init__(self) -> None:
        self._listeners: list[weakref.ref[Listener]] = []

    def subscribe(self, listener: Listener) -> None:
        """Add a listener."""
        self._listeners.append(weakref.ref(listener))

    def publish(self, message: str) -> int:
        """Call every living listener, in order; how many were called."""
        # Forget the references whose listener is gone, or the list itself would grow.
        self._listeners = [ref for ref in self._listeners if ref() is not None]
        called = 0
        for ref in self._listeners:
            listener = ref()
            if listener is not None:
                listener.notify(message)
                called += 1
        return called
