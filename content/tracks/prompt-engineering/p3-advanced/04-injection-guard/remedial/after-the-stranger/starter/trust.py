from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Tool:
    name: str
    reads_outside: bool = False
    private: bool = False
    acts: bool = False


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str


class Session:
    def __init__(self, tools: Iterable[Tool], trusted: Iterable[str] = ()) -> None:
        raise NotImplementedError("todo")

    def decide(self, tool: str, arguments: dict[str, Any]) -> Decision:
        raise NotImplementedError("todo")

    def done(self, tool: str, source: str = "") -> None:
        raise NotImplementedError("todo")

    def approve(self, tool: str, arguments: dict[str, Any]) -> None:
        raise NotImplementedError("todo")

    def child(self) -> "Session":
        raise NotImplementedError("todo")

    def take(self, child: "Session") -> None:
        raise NotImplementedError("todo")
