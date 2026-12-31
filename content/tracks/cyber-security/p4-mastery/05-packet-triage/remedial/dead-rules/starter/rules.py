"""Finds firewall rules that never decide anything."""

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


def covers(a: Rule, b: Rule) -> bool:
    raise NotImplementedError("todo covers")


def dead(rules: list[Rule]) -> list[Finding]:
    raise NotImplementedError("todo dead")


def open_to_all(rules: list[Rule], port: int, protocol: str) -> bool:
    raise NotImplementedError("todo open_to_all")
