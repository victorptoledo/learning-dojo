import heapq
import math
import re
from collections import defaultdict


class _UnionFind:
    """Disjoint sets that can grow, with path compression and union by size."""

    def __init__(self, elements: int = 0) -> None:
        self._parent = list(range(elements))
        self._size = [1] * elements
        self.sets = elements

    def add(self) -> None:
        self._parent.append(len(self._parent))
        self._size.append(1)
        self.sets += 1

    def find(self, x: int) -> int:
        parent = self._parent
        root = x
        while parent[root] != root:
            root = parent[root]
        while parent[x] != root:
            parent[x], x = root, parent[x]
        return root

    def union(self, a: int, b: int) -> bool:
        large, small = self.find(a), self.find(b)
        if large == small:
            return False
        if self._size[large] < self._size[small]:
            large, small = small, large
        self._parent[small] = large
        self._size[large] += self._size[small]
        self.sets -= 1
        return True


CODE = re.compile(r"[A-Z]{1,8}")


class FlightNetwork:
    """Airports joined by one-way routes, each with a price."""

    def __init__(self) -> None:
        self._ids: dict[str, int] = {}
        self._codes: list[str] = []
        self._degree: list[int] = []  # the routes of each airport, in or out
        self._outgoing: list[list[tuple[int, int]]] = []  # (to, price)
        self._routes: list[tuple[int, int, int]] = []  # (price, from, to)
        self._regions = _UnionFind()
        self._by_prefix: defaultdict[str, list[int]] = defaultdict(list)  # a flat trie

    def add_airport(self, code: str) -> None:
        """Adds an airport without routes; adding a known one does nothing."""
        _check_code(code)
        self._id_of(code)

    def add_route(self, start: str, to: str, price: int) -> None:
        """Adds a one-way route, and its airports when they are new."""
        _check_code(start)
        _check_code(to)
        if start == to:
            raise ValueError(f"a route joins two different airports, not {start} twice")
        if price < 0:
            raise ValueError(f"negative price {price}")
        a, b = self._id_of(start), self._id_of(to)
        self._routes.append((price, a, b))
        self._outgoing[a].append((b, price))
        self._degree[a] += 1
        self._degree[b] += 1
        self._regions.union(a, b)

    def connected(self, a: str, b: str) -> bool:
        """Whether a chain of routes, in either direction, joins the airports."""
        return self._regions.find(self._known(a)) == self._regions.find(self._known(b))

    def cheapest(self, start: str, to: str) -> int:
        """The lowest total price from one airport to another, or -1."""
        source, target = self._known(start), self._known(to)
        best: dict[int, float] = {source: 0}
        queue = [(0, source)]
        while queue:
            so_far, airport = heapq.heappop(queue)
            if airport == target:
                return so_far
            if so_far > best[airport]:
                continue  # an outdated entry
            for neighbour, price in self._outgoing[airport]:
                candidate = so_far + price
                if candidate < best.get(neighbour, math.inf):
                    best[neighbour] = candidate
                    heapq.heappush(queue, (candidate, neighbour))
        return -1

    def cheapest_within(self, start: str, to: str, max_flights: int) -> int:
        """The lowest total price with at most this number of flights, or -1."""
        source, target = self._known(start), self._known(to)
        if max_flights < 0:
            raise ValueError(f"negative flight limit {max_flights}")
        best = {source: 0}
        latest = {source: 0}  # what the last round made cheaper
        for _ in range(max_flights):
            improved: dict[int, int] = {}  # apart: each round adds one flight only
            for airport, so_far in latest.items():
                for neighbour, price in self._outgoing[airport]:
                    candidate = so_far + price
                    known = improved.get(neighbour, best.get(neighbour))
                    if known is None or candidate < known:
                        improved[neighbour] = candidate
            if not improved:
                break
            best |= improved
            latest = improved
        return best.get(target, -1)

    def suggest(self, prefix: str, limit: int) -> list[str]:
        """The codes with this prefix, the most routes first, then by code."""
        if prefix:
            _check_code(prefix)
        if limit < 0:
            raise ValueError(f"negative limit {limit}")
        ranked = ((-self._degree[i], self._codes[i]) for i in self._by_prefix.get(prefix, ()))
        return [code for _, code in heapq.nsmallest(limit, ranked)]

    def network_cost(self) -> int:
        """The lowest total price of routes, both ways, that join every airport, or -1."""
        if self._regions.sets > 1:
            return -1
        joined = _UnionFind(len(self._codes))
        return sum(price for price, a, b in sorted(self._routes) if joined.union(a, b))

    def _known(self, code: str) -> int:
        if code not in self._ids:
            raise ValueError(f"unknown airport {code}")
        return self._ids[code]

    def _id_of(self, code: str) -> int:
        if code in self._ids:
            return self._ids[code]
        new = self._ids[code] = len(self._codes)
        self._codes.append(code)
        self._degree.append(0)
        self._outgoing.append([])
        self._regions.add()
        for end in range(len(code) + 1):
            self._by_prefix[code[:end]].append(new)
        return new


def _check_code(code: str) -> None:
    if not CODE.fullmatch(code):
        raise ValueError(f"not an airport code: {code!r}")
