from dataclasses import dataclass

OVERHEAD = {"ipv4": 20, "ipv6": 40, "udp": 8, "tcp": 20, "gre": 4, "vxlan": 8, "ethernet": 14, "wireguard": 32}


@dataclass(frozen=True)
class Link:
    name: str
    mtu: int
    icmp: bool = True


@dataclass(frozen=True)
class Result:
    status: str
    pieces: int = 0
    at: str = ""
    mtu: int = 0


def inner_mtu(mtu: int, *tunnels: list[str]) -> int:
    raise NotImplementedError("todo")


def mss(mtu: int, ip: str = "ipv4") -> int:
    raise NotImplementedError("todo")


def efficiency(mtu: int, *tunnels: list[str], ip: str = "ipv4") -> float:
    raise NotImplementedError("todo")


def send(path: list[Link], size: int, df: bool = True) -> Result:
    raise NotImplementedError("todo")


def discover(path: list[Link], size: int) -> int | None:
    raise NotImplementedError("todo")


def diagnose(path: list[Link], tunnel_mss: int) -> str:
    raise NotImplementedError("todo")
