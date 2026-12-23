"""Review a network change before it goes in. See README.md."""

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


def problems(config: Config) -> list[str]:
    raise NotImplementedError("todo: check the links, then the next hops")


def trace(config: Config, flow: Flow, down: Set[str] = frozenset()) -> Path:
    raise NotImplementedError("todo: follow the packet link by link")


def works(config: Config, flow: Flow, down: Set[str] = frozenset()) -> bool:
    raise NotImplementedError("todo: check the flow and its reply")


def review(before: Config, after: Config, flows: list[Flow]) -> Review:
    raise NotImplementedError("todo: compare the two configurations flow by flow")
