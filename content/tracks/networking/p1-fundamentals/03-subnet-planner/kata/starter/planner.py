"""Plan the subnets of an office. See README.md."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Facts:
    network: str
    netmask: str
    broadcast: str | None
    first: str
    last: str
    usable: int


def facts(cidr: str) -> Facts:
    raise NotImplementedError("todo: describe the subnet an address belongs to")


def smallest_prefix(hosts: int) -> int:
    raise NotImplementedError("todo: find the longest prefix that holds this many hosts")


def plan(block: str, needs: dict[str, int]) -> dict[str, str]:
    raise NotImplementedError("todo: give every name its subnet, largest first")


def free(block: str, used: list[str]) -> list[str]:
    raise NotImplementedError("todo: list what is left of the block")


def summary(cidrs: list[str]) -> str:
    raise NotImplementedError("todo: find the smallest prefix that contains every network")
