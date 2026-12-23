"""Review a network change before it goes in. See README.md."""

import ipaddress
from collections.abc import Set
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Static:
    prefix: str
    via: str
    metric: int = 1


@dataclass(frozen=True)
class Rule:
    action: str  # permit or deny
    src: str
    dst: str
    port: int | None = None


@dataclass(frozen=True)
class Router:
    interfaces: dict[str, str]  # link -> address with prefix
    routes: list[Static] = field(default_factory=list)
    acl: list[Rule] = field(default_factory=list)


@dataclass(frozen=True)
class Host:
    link: str
    address: str
    gateway: str


@dataclass(frozen=True)
class Config:
    routers: dict[str, Router]
    hosts: dict[str, Host]


@dataclass(frozen=True)
class Flow:
    src: str
    dst: str
    port: int | None = None


@dataclass(frozen=True)
class Path:
    outcome: str
    routers: list[str]


@dataclass(frozen=True)
class Review:
    verdict: str
    problems: list[str]
    broken: list[Flow]
    fixed: list[Flow]
    moved: list[Flow]
    fragile: list[tuple[str, Flow]]


def _ip(cidr: str) -> str:
    return cidr.split("/")[0]


def _network(cidr: str):
    return ipaddress.ip_interface(cidr).network


def _holds(cidr: str, address: str) -> bool:
    return ipaddress.ip_address(address) in _network(cidr)


def _links(config: Config) -> dict[str, list[str]]:
    """The addresses on each link, those of routers first."""
    links: dict[str, list[str]] = {}
    for router in config.routers.values():
        for link, address in router.interfaces.items():
            links.setdefault(link, []).append(address)
    for host in config.hosts.values():
        links.setdefault(host.link, []).append(host.address)
    return links


def problems(config: Config) -> list[str]:
    found = set()
    sound = {}
    for link, addresses in _links(config).items():
        plain = [_ip(address) for address in addresses]
        found |= {f"duplicate address {ip} on {link}" for ip in plain if plain.count(ip) > 1}
        if len({_network(address) for address in addresses}) > 1:
            found.add(f"mismatched prefix on {link}")
        else:
            sound[link] = _network(addresses[0])
    names = sorted(sound)
    for i, first in enumerate(names):
        for second in names[i + 1:]:
            if sound[first].overlaps(sound[second]):
                found.add(f"overlap: {first} and {second}")
    for name, router in config.routers.items():
        for static in router.routes:
            if any(_ip(address) == static.via for address in router.interfaces.values()):
                found.add(f"{name}: next hop {static.via} is itself")
            elif not any(_holds(address, static.via) for address in router.interfaces.values()):
                found.add(f"{name}: next hop {static.via} is not on any link")
    return sorted(found)


def _permits(router: Router, src: str, dst: str, port: int | None) -> bool:
    for rule in router.acl:
        if not (_holds(rule.src, src) and _holds(rule.dst, dst)):
            continue
        if rule.port is None or rule.port == port:
            return rule.action == "permit"
    return True


def _next(router: Router, dst: str, down: Set[str]) -> tuple[str, str] | None:
    """The link and the address to send to, by the best route."""
    up = {link: address for link, address in router.interfaces.items() if link not in down}
    options = []
    for link, address in up.items():
        if _holds(address, dst):
            options.append((-_network(address).prefixlen, 0, 0, 0, link, dst))
    for static in router.routes:
        link = next((name for name, address in up.items() if _holds(address, static.via)), None)
        if link is not None and _holds(static.prefix, dst):
            via = int(ipaddress.ip_address(static.via))
            options.append((-_network(static.prefix).prefixlen, 1, static.metric, via, link, static.via))
    return min(options)[4:] if options else None


def trace(config: Config, flow: Flow, down: Set[str] = frozenset()) -> Path:
    source, target = config.hosts[flow.src], config.hosts[flow.dst]
    src, dst = _ip(source.address), _ip(target.address)
    link, towards = source.link, dst if _holds(source.address, dst) else source.gateway
    crossed: list[str] = []
    while True:
        if link in down:
            return Path("unreachable", crossed)
        if towards == dst and target.link == link:
            return Path("delivered", crossed)
        name = next(
            (n for n, r in config.routers.items() if link in r.interfaces and _ip(r.interfaces[link]) == towards),
            None,
        )
        if name is None:
            return Path("unreachable", crossed)
        if name in crossed:
            return Path("loop", crossed)
        crossed.append(name)
        router = config.routers[name]
        if not _permits(router, src, dst, flow.port):
            return Path("denied", crossed)
        step = _next(router, dst, down)
        if step is None:
            return Path("no route", crossed)
        link, towards = step


def works(config: Config, flow: Flow, down: Set[str] = frozenset()) -> bool:
    reply = Flow(flow.dst, flow.src)
    return all(trace(config, each, down).outcome == "delivered" for each in (flow, reply))


def review(before: Config, after: Config, flows: list[Flow]) -> Review:
    known = problems(before)
    new_problems = [problem for problem in problems(after) if problem not in known]
    worked = {flow: works(before, flow) for flow in flows}
    working = {flow: works(after, flow) for flow in flows}
    broken = [flow for flow in flows if worked[flow] and not working[flow]]
    fixed = [flow for flow in flows if working[flow] and not worked[flow]]
    moved = [
        flow for flow in flows
        if worked[flow] and working[flow] and trace(before, flow) != trace(after, flow)
    ]
    fragile = []
    for link in sorted(_links(after)):
        for flow in flows:
            if link in (after.hosts[flow.src].link, after.hosts[flow.dst].link):
                continue
            survived = worked[flow] and works(before, flow, {link})
            if working[flow] and survived and not works(after, flow, {link}):
                fragile.append((link, flow))
    if new_problems or broken:
        verdict = "reject"
    else:
        verdict = "needs review" if moved or fragile else "approve"
    return Review(verdict, new_problems, broken, fixed, moved, fragile)
