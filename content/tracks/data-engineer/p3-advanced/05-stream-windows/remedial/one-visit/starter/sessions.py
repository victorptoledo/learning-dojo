from dataclasses import dataclass


@dataclass(frozen=True)
class Session:
    key: str
    start: int
    end: int
    clicks: int


class Sessions:
    def __init__(self, gap: int, lateness: int) -> None:
        raise NotImplementedError("todo")

    def add(self, key: str, time: int) -> str:
        raise NotImplementedError("todo")

    def closed(self) -> list[Session]:
        raise NotImplementedError("todo")

    def open_sessions(self, key: str) -> list[Session]:
        raise NotImplementedError("todo")
