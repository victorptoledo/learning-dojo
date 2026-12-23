"""A connection tracker: remember conversations, not packets. See README.md."""

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Packet:
    proto: str
    src: str
    sport: int
    dst: str
    dport: int
    flags: str = ""
    about: "Packet | None" = None


@dataclass(frozen=True)
class Verdict:
    action: str
    state: str


class Firewall:
    def __init__(self, allow_new: Callable[[Packet], bool], max_entries: int = 1000):
        self._allow_new = allow_new
        self._max_entries = max_entries

    def handle(self, packet: Packet, now: float) -> Verdict:
        raise NotImplementedError("todo: find the conversation, or decide whether one may start")

    def entries(self, now: float) -> int:
        raise NotImplementedError("todo: count the conversations that have not expired")
