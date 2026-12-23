"""Say why a connection fails, and what it looks like from the client. See README.md."""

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


def route(subnet: Subnet, dst: str) -> str | None:
    raise NotImplementedError("todo: pick the longest matching prefix")


def explain(network: Network, src: str, dst: str, port: int) -> Verdict:
    raise NotImplementedError("todo: check each step in the order the packet meets it")


def audit(network: Network, expected: list[tuple[str, str, int, bool]]) -> list[str]:
    raise NotImplementedError("todo: list what differs from the expectations")
