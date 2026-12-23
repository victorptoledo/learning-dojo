"""A caching recursive resolver over a fake network. See README.md."""

from collections.abc import Callable
from dataclasses import dataclass, field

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


class Resolver:
    def __init__(self, query: Callable[[str, str, str], Reply], roots: list[str], clock: Callable[[], float]):
        self._query = query
        self._roots = roots
        self._clock = clock

    def resolve(self, name: str, rtype: str) -> Answer:
        raise NotImplementedError("todo: answer from the cache or walk down from the root")
