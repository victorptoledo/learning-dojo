from dataclasses import dataclass


@dataclass(frozen=True)
class Header:
    length: int
    total: int
    ttl: int
    protocol: int
    source: str
    target: str


def checksum(data: bytes) -> int:
    raise NotImplementedError("todo")


def read(packet: bytes) -> Header:
    raise NotImplementedError("todo")


def forward(packet: bytes) -> bytes | None:
    raise NotImplementedError("todo")
