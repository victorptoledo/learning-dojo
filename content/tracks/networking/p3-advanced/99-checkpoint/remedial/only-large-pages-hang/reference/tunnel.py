from dataclasses import dataclass

OVERHEAD = {"ipv4": 20, "ipv6": 40, "udp": 8, "tcp": 20, "gre": 4, "vxlan": 8, "ethernet": 14, "wireguard": 32}
HEADER = OVERHEAD["ipv4"]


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
    return mtu - sum(OVERHEAD[layer] for tunnel in tunnels for layer in tunnel)


def mss(mtu: int, ip: str = "ipv4") -> int:
    return mtu - OVERHEAD[ip] - OVERHEAD["tcp"]


def efficiency(mtu: int, *tunnels: list[str], ip: str = "ipv4") -> float:
    return mss(inner_mtu(mtu, *tunnels), ip) / mtu


def _cut(size: int, mtu: int) -> list[int]:
    if size <= mtu:
        return [size]
    room = (mtu - HEADER) // 8 * 8
    data = size - HEADER
    pieces = []
    # The last piece need not be a multiple of 8, so it may use all of the link.
    while data > mtu - HEADER:
        pieces.append(room + HEADER)
        data -= room
    return [*pieces, data + HEADER]


def send(path: list[Link], size: int, df: bool = True) -> Result:
    pieces = [size]
    for link in path:
        if df and size > link.mtu:
            return Result("too large", at=link.name, mtu=link.mtu) if link.icmp else Result("lost", at=link.name)
        pieces = [small for piece in pieces for small in _cut(piece, link.mtu)]
    return Result("delivered", pieces=len(pieces))


def discover(path: list[Link], size: int) -> int | None:
    while (result := send(path, size)).status == "too large":
        size = result.mtu
    return size if result.status == "delivered" else None


def diagnose(path: list[Link], tunnel_mss: int) -> str:
    size = tunnel_mss + HEADER + OVERHEAD["tcp"]
    found = discover(path, size)
    if found is None:
        return f"large pages hang: set the mss to {mss(min(link.mtu for link in path))}"
    return "ok" if found == size else "slow start"
