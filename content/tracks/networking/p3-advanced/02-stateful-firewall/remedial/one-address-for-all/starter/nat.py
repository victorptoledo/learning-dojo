from dataclasses import dataclass


@dataclass(frozen=True)
class Packet:
    src: str
    sport: int
    dst: str
    dport: int


class Nat:
    def __init__(self, public: str, ports: range, timeout: float = 120) -> None:
        raise NotImplementedError("todo")

    def out(self, packet: Packet, now: float) -> Packet | None:
        raise NotImplementedError("todo")

    def back(self, packet: Packet, now: float) -> Packet | None:
        raise NotImplementedError("todo")

    def forward(self, port: int, src: str, sport: int) -> None:
        raise NotImplementedError("todo")
