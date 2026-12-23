"""Switches, routers and a trace across the office. See README.md."""

from dataclasses import dataclass, field

BROADCAST = "ff:ff:ff:ff:ff:ff"


@dataclass(frozen=True)
class Frame:
    src: str
    dst: str


@dataclass(frozen=True)
class Host:
    address: str  # with its prefix: 10.0.10.20/24
    gateway: str | None = None


@dataclass(frozen=True)
class Router:
    interfaces: tuple[str, ...]  # with their prefixes
    routes: dict[str, str] = field(default_factory=dict)  # prefix -> next router


@dataclass(frozen=True)
class Network:
    hosts: dict[str, Host]
    routers: dict[str, Router]


@dataclass(frozen=True)
class Trace:
    outcome: str
    hops: list[str]


class Switch:
    def __init__(self, ports: dict[str, int]):
        self._ports = ports

    def receive(self, port: str, frame: Frame) -> list[str]:
        raise NotImplementedError("todo: learn the source, then forward or flood inside the VLAN")


def first_hop(host: Host, dst: str) -> str | None:
    raise NotImplementedError("todo: decide between the destination and the gateway")


def next_hop(router: Router, dst: str) -> str | None:
    raise NotImplementedError("todo: pick the longest matching prefix")


def trace(network: Network, src: str, dst: str, ttl: int = 30) -> Trace:
    raise NotImplementedError("todo: follow the packet router by router")


def diagnose(network: Network, a: str, b: str) -> str:
    raise NotImplementedError("todo: check both directions")
