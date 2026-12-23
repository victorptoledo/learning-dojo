"""Switches, routers and a trace across the office. See README.md."""

import ipaddress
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
        self._table: dict[tuple[int, str], str] = {}

    def receive(self, port: str, frame: Frame) -> list[str]:
        if port not in self._ports:
            raise ValueError(f"unknown port {port!r}")
        vlan = self._ports[port]
        self._table[(vlan, frame.src)] = port
        known = self._table.get((vlan, frame.dst))
        if frame.dst != BROADCAST and known is not None:
            return [] if known == port else [known]
        return sorted(p for p, v in self._ports.items() if v == vlan and p != port)


def first_hop(host: Host, dst: str) -> str | None:
    if ipaddress.ip_address(dst) in ipaddress.ip_interface(host.address).network:
        return dst
    return host.gateway


def next_hop(router: Router, dst: str) -> str | None:
    target = ipaddress.ip_address(dst)
    table = [(ipaddress.ip_interface(i).network, dst) for i in router.interfaces]
    table += [(ipaddress.ip_network(prefix), via) for prefix, via in router.routes.items()]
    matches = [(net.prefixlen, via) for net, via in table if target in net]
    return max(matches, key=lambda match: match[0])[1] if matches else None


def _ip(cidr: str) -> str:
    return cidr.split("/")[0]


def _on_link(interface: str, address: str) -> bool:
    return ipaddress.ip_address(address) in ipaddress.ip_interface(interface).network


def _answers(owner: str, address: str, sender: str) -> bool:
    """Does the interface `owner` hold `address` and share a network with `sender`?"""
    return _ip(owner) == address and _on_link(owner, _ip(sender))


def _sending_interface(router: Router, towards: str) -> str | None:
    return next((i for i in router.interfaces if _on_link(i, towards)), None)


def trace(network: Network, src: str, dst: str, ttl: int = 30) -> Trace:
    hops: list[str] = []
    towards = first_hop(network.hosts[src], dst)
    sender: str | None = network.hosts[src].address
    while True:
        if towards is None:
            return Trace("no route", hops)
        if sender is None:
            return Trace("host unreachable", hops)
        if towards == dst and any(_answers(h.address, dst, sender) for h in network.hosts.values()):
            return Trace("delivered", hops)
        name = next(
            (n for n, r in network.routers.items() if any(_answers(i, towards, sender) for i in r.interfaces)),
            None,
        )
        if name is None:
            return Trace("host unreachable", hops)
        hops.append(name)
        router = network.routers[name]
        if any(_ip(interface) == dst for interface in router.interfaces):
            return Trace("delivered", hops)
        ttl -= 1
        if ttl <= 0:
            return Trace("ttl exceeded", hops)
        towards = next_hop(router, dst)
        sender = _sending_interface(router, towards) if towards is not None else None


def diagnose(network: Network, a: str, b: str) -> str:
    for label, src, dst in (("forward", a, b), ("return", b, a)):
        result = trace(network, src, network.hosts[dst].address.split("/")[0])
        if result.outcome != "delivered":
            where = result.hops[-1] if result.hops else src
            return f"{label}: {result.outcome} at {where}"
    return "ok"
