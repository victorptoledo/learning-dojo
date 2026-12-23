"""Build DNS queries and decode responses, byte by byte. See README.md."""

from dataclasses import dataclass

TYPES = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "MX": 15, "TXT": 16, "AAAA": 28}
RCODES = {0: "NOERROR", 1: "FORMERR", 2: "SERVFAIL", 3: "NXDOMAIN", 5: "REFUSED"}


@dataclass(frozen=True)
class Record:
    name: str
    type: str
    ttl: int
    value: str


@dataclass(frozen=True)
class Response:
    id: int
    rcode: str
    authoritative: bool
    truncated: bool
    answers: list[Record]
    authority: list[Record]


def encode_name(name: str) -> bytes:
    raise NotImplementedError("todo: write each label with its length in front")


def build_query(id: int, name: str, rtype: str, recursion: bool = True) -> bytes:
    raise NotImplementedError("todo: write the header and one question")


def decode_name(message: bytes, offset: int) -> tuple[str, int]:
    raise NotImplementedError("todo: read labels and follow pointers backwards")


def parse_response(message: bytes) -> Response:
    raise NotImplementedError("todo: decode the header, skip the questions, read the records")
