"""Three small parts of a program that uses too much memory."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


class Listener(Protocol):
    """Anything that wants to hear about messages."""

    def notify(self, message: str) -> None: ...


# todo: no per-instance __dict__
@dataclass
class Point:
    """A position on a map."""

    x: float
    y: float


def longest_line(path: Path) -> int:
    """The length of the longest line, without its newline."""
    # todo: read the file line by line
    lines = path.read_text(encoding="utf-8").split("\n")
    return max(len(line) for line in lines)


class Bus:
    """Sends each message to every listener."""

    def __init__(self) -> None:
        self._listeners: list[Listener] = []

    def subscribe(self, listener: Listener) -> None:
        """Add a listener."""
        # todo: do not keep the listener alive
        self._listeners.append(listener)

    def publish(self, message: str) -> int:
        """Call every living listener, in order; how many were called."""
        for listener in self._listeners:
            listener.notify(message)
        return len(self._listeners)
