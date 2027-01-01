"""IPv4 networks such as 10.0.0.0/8."""

from collections.abc import Iterable
from ipaddress import IPv4Network


def parse_network(text: str) -> IPv4Network:
    """The network, with its host bits cleared. A bare address is a /32."""
    raise NotImplementedError("todo parse the network, and refuse anything that is not one")


def is_trusted(ip: str, networks: Iterable[IPv4Network]) -> bool:
    """Whether one of the networks has this address. Anything that is not an IPv4 address is not."""
    raise NotImplementedError("todo look for the address in every network")
