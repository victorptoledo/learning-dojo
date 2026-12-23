"""Plan the subnets of an office. See README.md."""

import ipaddress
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
    net = ipaddress.IPv4Network(cidr, strict=False)
    if net.prefixlen >= 31:
        first, last, broadcast = net[0], net[-1], None
    else:
        first, last, broadcast = net[1], net[-2], str(net[-1])
    usable = int(last) - int(first) + 1
    return Facts(str(net), str(net.netmask), broadcast, str(first), str(last), usable)


def smallest_prefix(hosts: int) -> int:
    if hosts < 1:
        raise ValueError("a subnet needs at least one host")
    if hosts <= 2:
        return 33 - hosts
    # hosts + 2 addresses, rounded up to a power of two
    prefix = 32 - (hosts + 1).bit_length()
    if prefix < 0:
        raise ValueError(f"{hosts} hosts do not fit in IPv4")
    return prefix


def plan(block: str, needs: dict[str, int]) -> dict[str, str]:
    net = ipaddress.IPv4Network(block)
    wanted = sorted((smallest_prefix(hosts), name) for name, hosts in needs.items())
    result = {}
    # Sizes only go down, so the next free address is always aligned for the next subnet.
    cursor, end = int(net[0]), int(net[-1]) + 1
    for prefix, name in wanted:
        size = 1 << (32 - prefix)
        if cursor + size > end:
            raise ValueError(f"no room in {block} for {name} (/{prefix})")
        result[name] = f"{ipaddress.IPv4Address(cursor)}/{prefix}"
        cursor += size
    return result


def free(block: str, used: list[str]) -> list[str]:
    net = ipaddress.IPv4Network(block)
    taken = sorted(ipaddress.IPv4Network(cidr) for cidr in used)
    left: list[ipaddress.IPv4Network] = []
    cursor, end = int(net[0]), int(net[-1]) + 1
    for subnet in taken:
        if not subnet.subnet_of(net):
            raise ValueError(f"{subnet} is outside {block}")
        start = int(subnet[0])
        if start < cursor:
            raise ValueError(f"{subnet} overlaps another subnet")
        left += _range(cursor, start)
        cursor = int(subnet[-1]) + 1
    left += _range(cursor, end)
    return [str(subnet) for subnet in left]


def _range(start: int, end: int) -> list[ipaddress.IPv4Network]:
    if start >= end:
        return []
    first, last = ipaddress.IPv4Address(start), ipaddress.IPv4Address(end - 1)
    return list(ipaddress.summarize_address_range(first, last))


def summary(cidrs: list[str]) -> str:
    if not cidrs:
        raise ValueError("nothing to summarise")
    networks = [ipaddress.IPv4Network(cidr) for cidr in cidrs]
    low = min(int(net[0]) for net in networks)
    high = max(int(net[-1]) for net in networks)
    prefix = 32 - (low ^ high).bit_length()
    return str(ipaddress.IPv4Network((low, prefix), strict=False))
