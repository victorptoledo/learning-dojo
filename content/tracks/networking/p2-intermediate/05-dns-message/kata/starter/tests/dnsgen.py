"""Builds the DNS responses that the tests decode. Read it to see which byte is where."""

import ipaddress
import struct

TYPES = {"A": 1, "NS": 2, "CNAME": 5, "SOA": 6, "MX": 15, "TXT": 16, "AAAA": 28}


def name(text: str) -> bytes:
    """A name with no compression: a length before each label, a zero at the end."""
    labels = [label for label in text.split(".") if label]
    return b"".join(bytes([len(label)]) + label.encode() for label in labels) + b"\x00"


def pointer(offset: int) -> bytes:
    """Two bytes whose first two bits are 1: 'the rest of the name is at this offset'."""
    return struct.pack("!H", 0xC000 | offset)


def rdata(rtype: str, value: str) -> bytes:
    if rtype in ("A", "AAAA"):
        return ipaddress.ip_address(value).packed
    if rtype == "MX":
        preference, host = value.split()
        return struct.pack("!H", int(preference)) + name(host)
    if rtype == "TXT":
        data = value.encode()
        chunks = [data[i:i + 255] for i in range(0, len(data), 255)]
        return b"".join(bytes([len(chunk)]) + chunk for chunk in chunks)
    return name(value)


def record(owner: bytes, rtype: str, ttl: int, value: str | bytes) -> bytes:
    data = value if isinstance(value, bytes) else rdata(rtype, value)
    return owner + struct.pack("!HHIH", TYPES[rtype], 1, ttl, len(data)) + data


def response(question: str, rtype: str, records: list[bytes], *, id: int = 0x1234, flags: int = 0x8180,
             authority: int = 0) -> bytes:
    """The last `authority` records go in the authority section, the others are answers."""
    header = struct.pack("!HHHHHH", id, flags, 1, len(records) - authority, authority, 0)
    return header + name(question) + struct.pack("!HH", TYPES[rtype], 1) + b"".join(records)
