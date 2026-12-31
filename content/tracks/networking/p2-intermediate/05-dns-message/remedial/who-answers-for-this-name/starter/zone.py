from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Record:
    name: str
    type: str
    value: str


@dataclass(frozen=True)
class Answer:
    status: str
    records: tuple[Record, ...] = ()


class Zone:
    def __init__(self, origin: str, records: Iterable[Record]) -> None:
        raise NotImplementedError("todo")

    def answer(self, name: str, type: str) -> Answer:
        raise NotImplementedError("todo")
