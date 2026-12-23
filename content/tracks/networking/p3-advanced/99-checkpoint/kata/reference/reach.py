"""Say why a connection fails, and what it looks like from the client. See README.md."""

import ipaddress
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Rule:
    cidr: str
    low: int
    high: int
    allow: bool = True


@dataclass(frozen=True)
class Subnet:
    cidr: str
    routes: dict[str, str]
    acl_in: list[Rule]
    acl_out: list[Rule]


@dataclass(frozen=True)
class Host:
    ip: str
    public_ip: str | None = None
    group_in: list[Rule] = field(default_factory=list)
    group_out: list[Rule] = field(default_factory=list)
    listening: dict[int, str] = field(default_factory=dict)


@dataclass(frozen=True)
class Network:
    subnets: dict[str, Subnet]
    hosts: dict[str, Host]


@dataclass(frozen=True)
class Verdict:
    ok: bool
    step: str
    symptom: str


REPLY_PORTS = (1024, 65535)


def _in(address: str, cidr: str) -> bool:
    return ipaddress.ip_address(address) in ipaddress.ip_network(cidr)


def _group_allows(rules: list[Rule], other: str, port: int) -> bool:
    return any(_in(other, rule.cidr) and rule.low <= port <= rule.high for rule in rules)


def _acl_allows(rules: list[Rule], other: str, low: int, high: int) -> bool:
    """Is every port from low to high allowed, when the first matching rule decides?"""
    port = low
    matching = [rule for rule in rules if _in(other, rule.cidr)]
    while port <= high:
        first = next((i for i, rule in enumerate(matching) if rule.low <= port <= rule.high), None)
        if first is None or not matching[first].allow:
            return False
        # The answer stays the same until this rule ends or an earlier one begins.
        ends = [rule.low for rule in matching[:first] if rule.low > port]
        port = min([matching[first].high + 1, *ends])
    return True


def _subnet_of(network: Network, host: Host) -> Subnet:
    return next(subnet for subnet in network.subnets.values() if _in(host.ip, subnet.cidr))


def route(subnet: Subnet, dst: str) -> str | None:
    matches = [cidr for cidr in subnet.routes if _in(dst, cidr)]
    best = max(matches, key=lambda cidr: ipaddress.ip_network(cidr).prefixlen, default=None)
    return None if best is None else subnet.routes[best]


def explain(network: Network, src: str, dst: str, port: int) -> Verdict:
    for step, passes in _steps(network, network.hosts[src], dst, port):
        if not passes:
            return Verdict(False, step, "refused" if step == "listening" else "timeout")
    return Verdict(True, "ok", "connected")


def _steps(network: Network, source: Host, dst: str, port: int):
    home = _subnet_of(network, source)
    target = network.hosts.get(dst)
    address = target.ip if target else dst
    away = _subnet_of(network, target) if target else None
    crosses = away is not home
    way_out = route(home, address)
    yield "source group", _group_allows(source.group_out, address, port)
    if crosses:
        yield "source acl out", _acl_allows(home.acl_out, address, port, port)
    if target is None:
        yield "source route", way_out == "nat" or (way_out == "internet" and source.public_ip is not None)
    else:
        yield "source route", way_out == "local"
    if target is not None and away is not None:
        if crosses:
            yield "target acl in", _acl_allows(away.acl_in, source.ip, port, port)
        yield "target group", _group_allows(target.group_in, source.ip, port)
        yield "listening", target.listening.get(port) in ("0.0.0.0", target.ip)
        if crosses:
            yield "return acl out", _acl_allows(away.acl_out, source.ip, *REPLY_PORTS)
        yield "return route", route(away, source.ip) == "local"
    if crosses:
        yield "return acl in", _acl_allows(home.acl_in, address, *REPLY_PORTS)


def audit(network: Network, expected: list[tuple[str, str, int, bool]]) -> list[str]:
    lines = []
    for src, dst, port, should_connect in expected:
        verdict = explain(network, src, dst, port)
        if should_connect and not verdict.ok:
            lines.append(f"{src} -> {dst}:{port} blocked at {verdict.step}")
        elif verdict.ok and not should_connect:
            lines.append(f"{src} -> {dst}:{port} is open")
    return lines
