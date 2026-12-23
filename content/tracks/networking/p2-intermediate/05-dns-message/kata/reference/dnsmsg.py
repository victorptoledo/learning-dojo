"""Build DNS queries and decode responses, byte by byte. See README.md."""

import ipaddress
import struct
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


TYPE_NAMES = {number: name for name, number in TYPES.items()}


def encode_name(name: str) -> bytes:
    text = name.removesuffix(".")
    out = bytearray()
    for label in text.split(".") if text else []:
        if not label.isascii() or not 1 <= len(label) <= 63:
            raise ValueError(f"bad label {label!r} in {name!r}")
        out.append(len(label))
        out += label.encode("ascii")
    out.append(0)
    if len(out) > 255:
        raise ValueError(f"name too long: {name!r}")
    return bytes(out)


def build_query(id: int, name: str, rtype: str, recursion: bool = True) -> bytes:
    if rtype not in TYPES:
        raise ValueError(f"unknown type {rtype!r}")
    flags = 0x0100 if recursion else 0
    header = struct.pack("!HHHHHH", id, flags, 1, 0, 0, 0)
    return header + encode_name(name) + struct.pack("!HH", TYPES[rtype], 1)


def decode_name(message: bytes, offset: int) -> tuple[str, int]:
    labels: list[str] = []
    after: int | None = None
    while True:
        length = _take(message, offset, 1)[0]
        if length >= 0xC0:
            target = (length & 0x3F) << 8 | _take(message, offset + 1, 1)[0]
            if target >= offset:
                raise ValueError("a compression pointer must go backwards")
            if after is None:
                after = offset + 2
            offset = target
        elif length >= 0x40:
            raise ValueError("bad label length")
        elif length == 0:
            return ".".join(labels) or ".", offset + 1 if after is None else after
        else:
            label = _take(message, offset + 1, length)
            labels.append(label.decode("ascii", "backslashreplace").lower())
            offset += 1 + length
            if sum(len(label) + 1 for label in labels) > 254:
                raise ValueError("name too long")


def _take(message: bytes, offset: int, size: int) -> bytes:
    data = message[offset:offset + size]
    if len(data) < size:
        raise ValueError("the message is cut short")
    return data


def _value(message: bytes, offset: int, size: int, rtype: int) -> str:
    data = _take(message, offset, size)
    kind = TYPE_NAMES.get(rtype)
    if kind == "A" and size == 4 or kind == "AAAA" and size == 16:
        return str(ipaddress.ip_address(data))
    if kind in ("CNAME", "NS"):
        return decode_name(message, offset)[0]
    if kind == "MX":
        preference = struct.unpack("!H", _take(data, 0, 2))[0]
        return f"{preference} {decode_name(message, offset + 2)[0]}"
    if kind == "TXT":
        text, at = b"", 0
        while at < size:
            text += _take(data, at + 1, data[at])
            at += 1 + data[at]
        return text.decode("utf-8", "replace")
    if kind in ("A", "AAAA"):
        raise ValueError("bad address length")
    return data.hex()


def _records(message: bytes, offset: int, count: int) -> tuple[list[Record], int]:
    records = []
    for _ in range(count):
        name, offset = decode_name(message, offset)
        rtype, _class, ttl, size = struct.unpack("!HHIH", _take(message, offset, 10))
        offset += 10
        value = _value(message, offset, size, rtype)
        records.append(Record(name, TYPE_NAMES.get(rtype, f"TYPE{rtype}"), ttl, value))
        offset += size
    return records, offset


def parse_response(message: bytes) -> Response:
    header = struct.unpack("!HHHHHH", _take(message, 0, 12))
    id, flags, questions, answers, authority, _additional = header
    if not flags & 0x8000:
        raise ValueError("this is a query, not a response")
    offset = 12
    for _ in range(questions):
        _, offset = decode_name(message, offset)
        _take(message, offset, 4)
        offset += 4
    answer_records, offset = _records(message, offset, answers)
    authority_records, offset = _records(message, offset, authority)
    rcode = flags & 0xF
    return Response(
        id=id,
        rcode=RCODES.get(rcode, f"RCODE{rcode}"),
        authoritative=bool(flags & 0x0400),
        truncated=bool(flags & 0x0200),
        answers=answer_records,
        authority=authority_records,
    )
