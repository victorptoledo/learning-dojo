"""An authoritative DNS server: the zone file, the lookup, the wire and the sockets."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Record:
    name: str  # lower case, complete, without the final dot
    ttl: int
    type: str
    value: str


@dataclass
class Zone:
    origin: str
    records: dict[str, dict[str, list[Record]]] = field(default_factory=dict)  # name -> type -> list


def parse_zone(text, origin=None):
    """The zone in a zone file. ValueError if anything is wrong with it."""
    raise NotImplementedError("todo: read the entries, then check the zone as a whole")
