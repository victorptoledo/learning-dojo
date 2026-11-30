"""The path of a packet: IPv4 headers, routing, TCP reassembly and NAT. See README.md."""

from dataclasses import dataclass


@dataclass(frozen=True)
class IPv4:
    src: str
    dst: str
    protocol: int
    ttl: int
    payload: bytes
    identification: int = 0


def checksum(data: bytes) -> int:
    raise NotImplementedError("todo: write checksum")


def parse_ipv4(packet: bytes) -> IPv4:
    raise NotImplementedError("todo: write parse_ipv4")


def build_ipv4(packet: IPv4) -> bytes:
    raise NotImplementedError("todo: write build_ipv4")
