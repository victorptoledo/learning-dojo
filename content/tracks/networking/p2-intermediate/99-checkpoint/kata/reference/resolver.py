"""A caching recursive resolver over a fake network. See README.md."""

from collections.abc import Callable
from dataclasses import dataclass, field, replace

MAX_QUERIES = 50
MAX_ALIASES = 8


@dataclass(frozen=True)
class Record:
    name: str
    type: str
    ttl: int
    value: str


@dataclass(frozen=True)
class Reply:
    rcode: str = "NOERROR"
    answers: list[Record] = field(default_factory=list)
    authority: list[Record] = field(default_factory=list)
    additional: list[Record] = field(default_factory=list)
    negative_ttl: int = 60


@dataclass(frozen=True)
class Answer:
    rcode: str
    records: list[Record]


class _Failed(Exception):
    """No server gave a usable answer."""


@dataclass(frozen=True)
class _Entry:
    expires: float
    rcode: str
    records: list[Record]


@dataclass(frozen=True)
class _Zone:
    expires: float
    servers: list[tuple[str, str | None]]  # (name, glue address)


def _inside(name: str, zone: str) -> bool:
    return zone == "" or name == zone or name.endswith("." + zone)


class Resolver:
    def __init__(self, query: Callable[[str, str, str], Reply], roots: list[str], clock: Callable[[], float]):
        self._query = query
        self._roots = roots
        self._clock = clock
        self._answers: dict[tuple[str, str], _Entry] = {}
        self._zones: dict[str, _Zone] = {}
        self._budget = 0
        self._resolving: set[str] = set()  # name servers being looked up right now

    def resolve(self, name: str, rtype: str) -> Answer:
        self._budget = MAX_QUERIES
        try:
            return self._resolve(name.lower().removesuffix("."), rtype)
        except _Failed:
            return Answer("SERVFAIL", [])

    def _resolve(self, name: str, rtype: str) -> Answer:
        collected: list[Record] = []
        for _ in range(MAX_ALIASES + 1):
            entry = self._lookup(name, rtype)
            left = int(entry.expires - self._clock())
            collected += [replace(record, ttl=min(record.ttl, left)) for record in entry.records]
            if rtype == "CNAME" or not entry.records or entry.records[-1].type != "CNAME":
                return Answer(entry.rcode, collected)
            name = entry.records[-1].value
        raise _Failed

    def _lookup(self, name: str, rtype: str) -> _Entry:
        """One step: the records of `name`, or its alias, from the cache or the network."""
        for kind in (rtype, "CNAME"):
            entry = self._answers.get((name, kind))
            if entry and self._clock() < entry.expires and (kind == rtype or entry.records):
                return entry
        reply = self._ask_down(name, rtype)
        now = self._clock()
        if not reply.answers:
            entry = _Entry(now + reply.negative_ttl, reply.rcode, [])
            self._answers[(name, rtype)] = entry
            return entry
        # A reply may already hold the whole chain: keep each name's records on their own.
        groups: dict[tuple[str, str], list[Record]] = {}
        for record in reply.answers:
            if record.type in (rtype, "CNAME"):
                groups.setdefault((record.name, record.type), []).append(record)
        wanted = groups.get((name, rtype)) or groups.get((name, "CNAME"))
        if not wanted:
            raise _Failed
        current: str | None = name
        while current is not None:
            key = (current, rtype) if (current, rtype) in groups else (current, "CNAME")
            records = groups.pop(key, None)
            if records is None:
                break
            self._answers[key] = _Entry(now + min(r.ttl for r in records), "NOERROR", records)
            current = records[-1].value if key[1] == "CNAME" and rtype != "CNAME" else None
        return _Entry(now + min(r.ttl for r in wanted), "NOERROR", wanted)

    def _closest_zone(self, name: str) -> str:
        labels = name.split(".")
        for start in range(len(labels)):
            zone = ".".join(labels[start:])
            known = self._zones.get(zone)
            if known and self._clock() < known.expires:
                return zone
        return ""

    def _ask_down(self, name: str, rtype: str) -> Reply:
        zone = self._closest_zone(name)
        while True:
            reply, referral = self._ask_zone(zone, name, rtype)
            if referral is None:
                return reply
            zone = referral

    def _addresses(self, zone: str):
        if zone == "":
            yield from self._roots
            return
        for server, glue in self._zones[zone].servers:
            if glue is not None:
                yield glue
                continue
            if server in self._resolving:
                continue  # it would need itself
            self._resolving.add(server)
            try:
                found = self._resolve(server, "A")
            except _Failed:
                continue
            finally:
                self._resolving.discard(server)
            yield from (record.value for record in found.records if record.type == "A")

    def _ask_zone(self, zone: str, name: str, rtype: str) -> tuple[Reply, str | None]:
        """The first usable reply from the servers of `zone`, and the zone it refers to."""
        for address in self._addresses(zone):
            if self._budget == 0:
                raise _Failed
            self._budget -= 1
            try:
                reply = self._query(address, name, rtype)
            except TimeoutError:
                continue
            if reply.rcode not in ("NOERROR", "NXDOMAIN"):
                continue
            servers = [record for record in reply.authority if record.type == "NS"]
            if reply.answers or reply.rcode == "NXDOMAIN" or not servers:
                return reply, None
            child = servers[0].name
            if _inside(name, child) and len(child) > len(zone) and _inside(child, zone):
                self._remember(zone, child, servers, reply.additional)
                return reply, child
        raise _Failed

    def _remember(self, zone: str, child: str, servers: list[Record], additional: list[Record]) -> None:
        glue = {
            record.name: record.value
            for record in additional
            if record.type == "A" and _inside(record.name, zone)
        }
        known = [(record.value, glue.get(record.value)) for record in servers if record.name == child]
        expires = self._clock() + min(record.ttl for record in servers)
        self._zones[child] = _Zone(expires, known)
