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


Key = tuple[str, str, int, str, int]


def _key(packet: Packet) -> Key:
    return (packet.proto, packet.src, packet.sport, packet.dst, packet.dport)


def _reverse(key: Key) -> Key:
    proto, src, sport, dst, dport = key
    return (proto, dst, dport, src, sport)


@dataclass
class _Entry:
    last: float
    replied: bool = False
    fin_forward: bool = False
    fin_back: bool = False

    def closing(self) -> bool:
        return self.fin_forward and self.fin_back

    def timeout(self, proto: str) -> int:
        if proto == "tcp":
            return 7200 if self.replied and not self.closing() else 120
        if proto == "udp":
            return 120 if self.replied else 30
        return 30


class Firewall:
    def __init__(self, allow_new: Callable[[Packet], bool], max_entries: int = 1000):
        self._allow_new = allow_new
        self._max_entries = max_entries
        self._table: dict[Key, _Entry] = {}

    def handle(self, packet: Packet, now: float) -> Verdict:
        if packet.about is not None:
            known = self._find(_key(packet.about), now) is not None
            return Verdict("accept", "related") if known else Verdict("drop", "invalid")
        key = self._find(_key(packet), now)
        if key is not None:
            entry = self._table[key]
            forward = key == _key(packet)
            if not (packet.flags == "S" and forward and entry.closing()):
                return self._track(key, entry, packet, forward, now)
            del self._table[key]
        if packet.proto == "tcp" and packet.flags != "S":
            return Verdict("drop", "invalid")
        if not self._allow_new(packet) or self.entries(now) >= self._max_entries:
            return Verdict("drop", "new")
        self._table[_key(packet)] = _Entry(now)
        return Verdict("accept", "new")

    def entries(self, now: float) -> int:
        for key in [k for k, entry in self._table.items() if now >= entry.last + entry.timeout(k[0])]:
            del self._table[key]
        return len(self._table)

    def _find(self, key: Key, now: float) -> Key | None:
        """The key of the live conversation this packet belongs to, in either direction."""
        for candidate in (key, _reverse(key)):
            entry = self._table.get(candidate)
            if entry is None:
                continue
            if now < entry.last + entry.timeout(candidate[0]):
                return candidate
            del self._table[candidate]
        return None

    def _track(self, key: Key, entry: _Entry, packet: Packet, forward: bool, now: float) -> Verdict:
        if packet.proto == "tcp" and "R" in packet.flags:
            del self._table[key]
            return Verdict("accept", "established")
        entry.last = now
        if not forward:
            entry.replied = True
        if packet.proto == "tcp" and "F" in packet.flags:
            if forward:
                entry.fin_forward = True
            else:
                entry.fin_back = True
        return Verdict("accept", "established")
