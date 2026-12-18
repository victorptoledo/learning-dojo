"""Packet triage: read a capture, apply firewall rules and flag reconnaissance. See README.md."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Packet:
    ts: float
    src: str
    dst: str
    proto: str
    sport: int | None = None
    dport: int | None = None
    flags: str = ""
    icmp_type: int | None = None


@dataclass(frozen=True)
class Finding:
    kind: str
    src: str
    dst: str | None
    technique: str
    count: int


def parse_pcap(data: bytes) -> list[Packet]:
    raise NotImplementedError


class Firewall:
    def __init__(self, rules: list[str]):
        self._rules = rules

    def decide(self, packet: Packet) -> str:
        return "allow"


def detect(packets: list[Packet], threshold: int = 10) -> list[Finding]:
    return []
