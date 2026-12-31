"""Finds firewall rules that never decide anything."""

from ipaddress import IPv4Network, IPv6Network, ip_network
from typing import NamedTuple


class Rule(NamedTuple):
    name: str
    action: str
    source: str
    ports: range
    protocol: str


class Finding(NamedTuple):
    rule: str
    by: str
    kind: str


def _network(rule: Rule) -> IPv4Network | IPv6Network:
    if not rule.ports:
        raise ValueError(f"{rule.name} has no ports")
    return ip_network(rule.source)


def covers(a: Rule, b: Rule) -> bool:
    outer, inner = _network(a), _network(b)
    return (
        outer.version == inner.version
        and inner.subnet_of(outer)
        and a.ports.start <= b.ports.start
        and b.ports.stop <= a.ports.stop
        and a.protocol in ("any", b.protocol)
    )


def dead(rules: list[Rule]) -> list[Finding]:
    findings = []
    for place, rule in enumerate(rules):
        _network(rule)
        for earlier in rules[:place]:
            if covers(earlier, rule):
                kind = "useless" if earlier.action == rule.action else "ignored"
                findings.append(Finding(rule.name, earlier.name, kind))
                break
    return findings


def open_to_all(rules: list[Rule], port: int, protocol: str) -> bool:
    question = Rule("everybody", "allow", "0.0.0.0/0", range(port, port + 1), protocol)
    for rule in rules:
        _network(rule)  # a rule without sense is an error, also behind the one that decides
    for rule in rules:
        if covers(rule, question):
            return rule.action == "allow"
    return False
