"""BGP decisions: which route to use and what to tell each neighbour. See README.md."""

import ipaddress
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Route:
    prefix: str
    as_path: tuple[int, ...]
    neighbour: str
    local_pref: int = 100
    med: int = 0
    igp_cost: int = 0


@dataclass(frozen=True)
class Roa:
    prefix: str
    max_length: int
    asn: int


PREFERENCE = {"customer": 300, "peer": 200, "provider": 100}


def validity(roas: tuple[Roa, ...] | list[Roa], route: Route) -> str:
    prefix = ipaddress.ip_network(route.prefix)
    covering = [roa for roa in roas if _covers(roa.prefix, prefix)]
    if not covering:
        return "not-found"
    if any(roa.asn == route.as_path[-1] and prefix.prefixlen <= roa.max_length for roa in covering):
        return "valid"
    return "invalid"


def _covers(outer: str, inner) -> bool:
    network = ipaddress.ip_network(outer)
    return network.version == inner.version and inner.subnet_of(network)


def best(routes: list[Route]) -> Route:
    if not routes:
        raise ValueError("no routes to choose from")
    top = max(route.local_pref for route in routes)
    left = [route for route in routes if route.local_pref == top]
    shortest = min(len(route.as_path) for route in left)
    left = [route for route in left if len(route.as_path) == shortest]
    lowest: dict[int, int] = {}
    for route in left:
        via = route.as_path[0]
        lowest[via] = min(route.med, lowest.get(via, route.med))
    left = [route for route in left if route.med == lowest[route.as_path[0]]]
    return min(left, key=lambda route: (route.igp_cost, int(ipaddress.ip_address(route.neighbour))))


class Speaker:
    def __init__(self, asn: int, relations: dict[str, str], roas: tuple[Roa, ...] | list[Roa] = ()):
        self._asn = asn
        self._relations = relations
        self._roas = roas
        self._routes: dict[tuple[str, str], Route] = {}  # (neighbour, prefix) -> route

    def receive(self, route: Route) -> None:
        if route.neighbour not in self._relations:
            raise ValueError(f"unknown neighbour {route.neighbour}")
        self.withdraw(route.neighbour, route.prefix)
        if self._asn in route.as_path or validity(self._roas, route) == "invalid":
            return
        preference = PREFERENCE[self._relations[route.neighbour]]
        self._routes[(route.neighbour, route.prefix)] = replace(route, local_pref=preference)

    def withdraw(self, neighbour: str, prefix: str) -> None:
        self._routes.pop((neighbour, prefix), None)

    def neighbour_down(self, neighbour: str) -> None:
        self._routes = {key: route for key, route in self._routes.items() if key[0] != neighbour}

    def table(self) -> dict[str, Route]:
        by_prefix: dict[str, list[Route]] = {}
        for route in self._routes.values():
            by_prefix.setdefault(route.prefix, []).append(route)
        return {prefix: best(routes) for prefix, routes in by_prefix.items()}

    def lookup(self, address: str) -> Route | None:
        target = ipaddress.ip_address(address)
        matches = [route for prefix, route in self.table().items() if target in ipaddress.ip_network(prefix)]
        return max(matches, key=lambda route: ipaddress.ip_network(route.prefix).prefixlen, default=None)

    def announce(self, neighbour: str) -> list[Route]:
        everything = self._relations[neighbour] == "customer"
        return [
            replace(route, as_path=(self._asn, *route.as_path), local_pref=100, med=0, igp_cost=0)
            for _, route in sorted(self.table().items())
            if route.neighbour != neighbour and (everything or self._relations[route.neighbour] == "customer")
        ]
