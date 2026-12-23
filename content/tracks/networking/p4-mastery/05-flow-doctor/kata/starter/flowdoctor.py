"""Read a TCP connection captured with tcpdump and say what is wrong. See README.md."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Segment:
    time: float
    src: str
    sport: int
    dst: str
    dport: int
    flags: str
    seq: int | None
    ack: int | None
    win: int
    mss: int | None
    length: int


@dataclass(frozen=True)
class Diagnosis:
    verdict: str
    detail: str


def parse(text: str) -> list[Segment]:
    raise NotImplementedError("todo: read one segment per line that matches")


def summary(segments: list[Segment]) -> dict:
    raise NotImplementedError("todo: measure the handshake, the repeats and the bytes")


def diagnose(segments: list[Segment]) -> Diagnosis:
    raise NotImplementedError("todo: check the rows of the table in order")
