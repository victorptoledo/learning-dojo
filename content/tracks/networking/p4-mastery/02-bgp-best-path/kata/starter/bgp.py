"""BGP decisions: which route to use and what to tell each neighbour. See README.md."""

from dataclasses import dataclass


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
    raise NotImplementedError("todo: compare the origin and the length with the ROAs that cover the route")


def best(routes: list[Route]) -> Route:
    raise NotImplementedError("todo: keep the winners of each step")


class Speaker:
    def __init__(self, asn: int, relations: dict[str, str], roas: tuple[Roa, ...] | list[Roa] = ()):
        self._asn = asn
        self._relations = relations
        self._roas = roas

    def receive(self, route: Route) -> None:
        raise NotImplementedError("todo: replace the old route, then accept or reject the new one")

    def withdraw(self, neighbour: str, prefix: str) -> None:
        raise NotImplementedError("todo: forget one route")

    def neighbour_down(self, neighbour: str) -> None:
        raise NotImplementedError("todo: forget every route of the neighbour")

    def table(self) -> dict[str, Route]:
        raise NotImplementedError("todo: choose the best route of each prefix")

    def lookup(self, address: str) -> Route | None:
        raise NotImplementedError("todo: find the longest prefix that contains the address")

    def announce(self, neighbour: str) -> list[Route]:
        raise NotImplementedError("todo: choose what this neighbour may hear")
