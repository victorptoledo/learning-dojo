import json
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit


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


def _host(source: str) -> str:
    """The host of an address, without a name, a password or a port."""
    parts = urlsplit(source if "://" in source else f"//{source}")
    return (parts.hostname or "").rstrip(".")


def _call(tool: str, arguments: dict[str, Any]) -> tuple[str, str]:
    return tool, json.dumps(arguments, sort_keys=True)


class Session:
    def __init__(self, tools: Iterable[Tool], trusted: Iterable[str] = ()) -> None:
        self._tools = {tool.name: tool for tool in tools}
        self._trusted = {host.lower() for host in trusted}
        self._stranger: str | None = None
        self._private = False
        self._approved: list[tuple[str, str]] = []

    def decide(self, tool: str, arguments: dict[str, Any]) -> Decision:
        if tool not in self._tools:
            return Decision(False, "unknown tool")
        if not self._tools[tool].acts:
            return Decision(True, "reading")
        if self._stranger is None:
            return Decision(True, "clean")
        call = _call(tool, arguments)
        if call in self._approved:
            self._approved.remove(call)
            return Decision(True, "approved")
        private = ", and private data" if self._private else ""
        return Decision(False, f"ask a person: read {self._stranger} before{private}")

    def _is_trusted(self, source: str) -> bool:
        host = _host(source)
        return any(host == trusted or host.endswith(f".{trusted}") for trusted in self._trusted)

    def done(self, tool: str, source: str = "") -> None:
        known = self._tools[tool]
        if known.reads_outside and self._stranger is None and not self._is_trusted(source):
            self._stranger = _host(source) or "something from outside"
        self._private = self._private or known.private

    def approve(self, tool: str, arguments: dict[str, Any]) -> None:
        self._approved.append(_call(tool, arguments))

    def child(self) -> "Session":
        return Session(self._tools.values(), self._trusted)

    def take(self, child: "Session") -> None:
        if self._stranger is None:
            self._stranger = child._stranger
        self._private = self._private or child._private
