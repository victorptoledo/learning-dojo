from dataclasses import dataclass


@dataclass(frozen=True)
class Ack:
    ack: int
    window: int
    blocks: tuple[tuple[int, int], ...] = ()


class Receiver:
    def __init__(self, size: int) -> None:
        self.ready = 0

    def segment(self, seq: int, data: bytes) -> Ack:
        raise NotImplementedError("todo")

    def read(self, n: int) -> bytes:
        raise NotImplementedError("todo")
