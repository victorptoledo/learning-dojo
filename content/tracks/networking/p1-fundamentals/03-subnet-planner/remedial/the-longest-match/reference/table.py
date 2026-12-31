from collections.abc import Iterator
from ipaddress import IPv4Address, IPv4Network, collapse_addresses

BITS = 32


class Table:
    def __init__(self) -> None:
        # One dictionary for each length: the first address of the block -> the target.
        self._routes: list[dict[int, str]] = [{} for _ in range(BITS + 1)]

    def add(self, prefix: str, via: str) -> None:
        network = IPv4Network(prefix)
        self._routes[network.prefixlen][int(network.network_address)] = via

    def remove(self, prefix: str) -> None:
        network = IPv4Network(prefix)
        del self._routes[network.prefixlen][int(network.network_address)]

    def _matches(self, address: int, longest: int = BITS) -> Iterator[tuple[IPv4Network, str]]:
        for length in range(longest, -1, -1):
            start = address >> (BITS - length) << (BITS - length)
            if start in self._routes[length]:
                yield IPv4Network((start, length)), self._routes[length][start]

    def lookup(self, address: str) -> str | None:
        return next((via for _, via in self._matches(int(IPv4Address(address)))), None)

    def why(self, address: str) -> list[str]:
        return [f"{network} via {via}" for network, via in self._matches(int(IPv4Address(address)))]

    def useless(self) -> list[str]:
        # In this order, everything inside of a block stands directly behind it.
        networks = sorted(IPv4Network((start, length)) for length, routes in enumerate(self._routes) for start in routes)
        return [str(network) for i, network in enumerate(networks) if self._is_useless(network, networks[i + 1 :])]

    def _is_useless(self, network: IPv4Network, following: list[IPv4Network]) -> bool:
        start = int(network.network_address)
        via = self._routes[network.prefixlen][start]
        around = next((target for _, target in self._matches(start, network.prefixlen - 1)), None)
        if around == via:
            return True
        inside = []
        for other in following:
            if not other.subnet_of(network):
                break
            inside.append(other)
        return list(collapse_addresses(inside)) == [network]
