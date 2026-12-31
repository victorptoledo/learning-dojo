from dataclasses import dataclass


@dataclass(frozen=True)
class Hop:
    number: int
    host: str | None
    loss: float
    sent: int
    avg: float
    best: float


@dataclass(frozen=True)
class Finding:
    kind: str
    hop: int
    text: str


def parse(text: str) -> list[Hop]:
    raise NotImplementedError("todo")


def diagnose(hops: list[Hop]) -> list[Finding]:
    raise NotImplementedError("todo")
