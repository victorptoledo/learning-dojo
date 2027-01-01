"""IPv4 networks such as 10.0.0.0/8."""

import re
from collections.abc import Iterable
from ipaddress import IPv4Address, IPv4Network


def parse_network(text: str) -> IPv4Network:
    """The network, with its host bits cleared. A bare address is a /32."""
    if "/" in text and not re.search(r"/[0-9]{1,2}$", text):
        raise ValueError(f"not a prefix length: {text}")
    return IPv4Network(text, strict=False)


def is_trusted(ip: str, networks: Iterable[IPv4Network]) -> bool:
    """Whether one of the networks has this address. Anything that is not an IPv4 address is not."""
    try:
        address = IPv4Address(ip)
    except ValueError:
        return False
    return any(address in network for network in networks)
