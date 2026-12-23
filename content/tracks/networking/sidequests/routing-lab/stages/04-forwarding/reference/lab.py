"""A routing laboratory: a network in a text file, its routes, its failures and its limits."""

import heapq
import zlib
from dataclasses import dataclass
from ipaddress import IPv4Network, ip_address


@dataclass(frozen=True)
class Link:
    a: str
    b: str
    cost: int  # from a to b
    back: int  # from b to a
    capacity: int = 1000  # Mbit/s in each direction

    @property
    def name(self):
        return "-".join(sorted((self.a, self.b)))


@dataclass(frozen=True)
class Net:
    prefix: IPv4Network
    node: str
    cost: int = 0


@dataclass(frozen=True)
class Topology:
    nodes: tuple[str, ...]  # sorted
    links: tuple[Link, ...]
    nets: tuple[Net, ...]


def parse(text):
    """The topology in a text. ValueError with the line if something is wrong."""
    nodes, links, nets = set(), {}, {}
    for number, line in enumerate(text.splitlines(), 1):
        words = line.partition("#")[0].split()
        try:
            match words:
                case []:
                    pass
                case ["node", *names] if names:
                    if nodes & set(names) or len(set(names)) < len(names):
                        raise ValueError("node twice")
                    if any("-" in name for name in names):
                        raise ValueError("a name cannot have a hyphen")
                    nodes |= set(names)
                case ["link", a, b, *options]:
                    values = _options(options, {"cost": 1, "back": None, "capacity": 1000}, 1)
                    back = values["back"] or values["cost"]
                    link = Link(a, b, values["cost"], back, values["capacity"])
                    if not {a, b} <= nodes or a == b or link.name in links:
                        raise ValueError("unknown node, loop or link twice")
                    links[link.name] = link
                case ["net", prefix, node, *options]:
                    net = Net(IPv4Network(prefix), node, **_options(options, {"cost": 0}, 0))
                    if node not in nodes or (net.prefix, node) in nets:
                        raise ValueError("unknown node or net twice")
                    nets[net.prefix, node] = net
                case _:
                    raise ValueError("unknown line")
        except ValueError as error:
            raise ValueError(f"line {number}: {error}") from None
    return Topology(tuple(sorted(nodes)), tuple(links.values()), tuple(nets.values()))


def _options(words, defaults, least):
    values, seen = dict(defaults), set()
    if len(words) % 2:
        raise ValueError("option without a value")
    for name, value in zip(words[::2], words[1::2], strict=True):
        if name not in defaults or name in seen or not value.isdecimal() or int(value) < least:
            raise ValueError(f"bad option {name} {value}")
        seen.add(name)
        values[name] = int(value)
    return values


def neighbours(topology, node, down=frozenset()):
    """The cost to each neighbour. `down` has names of nodes and links that do not work."""
    found = {}
    for link in topology.links:
        if node in (link.a, link.b) and not {link.a, link.b, link.name} & set(down):
            other, cost = (link.b, link.cost) if node == link.a else (link.a, link.back)
            found[other] = cost
    return found


def islands(topology, down=frozenset()):
    """The groups of nodes that can reach each other: sorted lists, in order."""
    groups, seen = [], set(down)
    for start in topology.nodes:
        if start in seen:
            continue
        group, pending = {start}, [start]
        while pending:
            for other in neighbours(topology, pending.pop(), down):
                if other not in group:
                    group.add(other)
                    pending.append(other)
        seen |= group
        groups.append(sorted(group))
    return groups


def weak_points(topology):
    """The nodes and links whose failure divides the others."""
    before = len(islands(topology))
    names = [*topology.nodes, *(link.name for link in topology.links)]
    alone = {group[0] for group in islands(topology) if len(group) == 1}
    return sorted(n for n in names if n not in alone and len(islands(topology, {n})) > before)


@dataclass(frozen=True)
class Route:
    cost: int
    hops: frozenset[str]  # the neighbours to use; empty in the node that has the network


def spf(topology, root, down=frozenset()):
    """Dijkstra from a node: the best route to each node that it reaches, with all the ties."""
    if root in down:
        return {}
    costs, hops, done, heap = {root: 0}, {root: frozenset()}, set(), [(0, root)]
    while heap:
        cost, node = heapq.heappop(heap)
        if node in done:
            continue
        done.add(node)
        for other, step in neighbours(topology, node, down).items():
            via = frozenset([other]) if node == root else hops[node]
            total = cost + step
            if total < costs.get(other, total + 1):
                costs[other], hops[other] = total, via
                heapq.heappush(heap, (total, other))
            elif total == costs[other] and other != root:
                hops[other] |= via
    return {node: Route(costs[node], hops[node]) for node in costs}


def table(topology, root, down=frozenset()):
    """The routing table of a node: the best route to each network."""
    reached, best = spf(topology, root, down), {}
    for net in topology.nets:
        if net.node not in reached:
            continue
        to_node = reached[net.node]
        cost, known = to_node.cost + net.cost, best.get(net.prefix)
        if known is None or cost < known.cost:
            best[net.prefix] = Route(cost, to_node.hops)
        elif cost == known.cost:
            local = not known.hops or not to_node.hops
            best[net.prefix] = Route(cost, frozenset() if local else known.hops | to_node.hops)
    return best


def tables(topology, down=frozenset()):
    """The table of every node that is up."""
    return {node: table(topology, node, down) for node in topology.nodes if node not in down}


@dataclass(frozen=True)
class Lsa:
    """What a router says about itself."""

    origin: str
    sequence: int
    links: tuple[tuple[str, int], ...]  # (neighbour, cost), sorted
    nets: tuple[Net, ...] = ()


class Router:
    """A link-state router. Its methods return the messages to send: [(neighbour, Lsa)]."""

    def __init__(self, name, nets=()):
        self.name, self.nets = name, tuple(nets)
        self.links = {}
        self.database = {name: Lsa(name, 1, (), self.nets)}

    def link_up(self, neighbour, cost):
        """A link works, or its cost changed."""
        new = neighbour not in self.links
        if self.links.get(neighbour) == cost:
            return []
        self.links[neighbour] = cost
        before = [lsa for origin, lsa in sorted(self.database.items()) if origin != self.name]
        return self._originate() + [(neighbour, lsa) for lsa in before if new]

    def link_down(self, neighbour):
        if self.links.pop(neighbour, None) is None:
            return []
        return self._originate()

    def receive(self, neighbour, lsa):
        if neighbour not in self.links:
            return []
        known = self.database.get(lsa.origin)
        if known and lsa == known:
            return []
        if lsa.origin == self.name:
            if lsa.sequence < known.sequence:
                return [(neighbour, known)]
            return self._originate(lsa.sequence)
        if known and lsa.sequence <= known.sequence:
            return [(neighbour, known)] if lsa.sequence < known.sequence else []
        self.database[lsa.origin] = lsa
        return self._flood(lsa, neighbour)

    def view(self):
        """The topology that this router knows. A link counts when both ends announce it."""
        costs = {(x.origin, other): cost for x in self.database.values() for other, cost in x.links}
        links = [
            Link(a, b, cost, costs[b, a])
            for (a, b), cost in sorted(costs.items())
            if a < b and (b, a) in costs
        ]
        nets = [net for _, lsa in sorted(self.database.items()) for net in lsa.nets]
        return Topology(tuple(sorted(self.database)), tuple(links), tuple(nets))

    def table(self):
        return table(self.view(), self.name)

    def _originate(self, at_least=0):
        sequence = max(self.database[self.name].sequence, at_least) + 1
        lsa = Lsa(self.name, sequence, tuple(sorted(self.links.items())), self.nets)
        self.database[self.name] = lsa
        return self._flood(lsa)

    def _flood(self, lsa, sender=None):
        return [(other, lsa) for other in sorted(self.links) if other != sender]


@dataclass(frozen=True)
class Trace:
    outcome: str  # delivered, no route, dead end or loop
    nodes: tuple[str, ...]


def find(routes, address):
    """The route with the longest prefix that contains the address, or None."""
    address = ip_address(address)
    matching = [prefix for prefix in routes if address in prefix]
    return routes[max(matching, key=lambda p: p.prefixlen)] if matching else None


def choose(node, hops, flow):
    """The next hop of a flow, always the same one."""
    ordered = sorted(hops)
    return ordered[zlib.crc32(f"{node}|{flow}".encode()) % len(ordered)]


def forward(tables, source, address, flow="", down=frozenset()):
    """Follow a packet with the tables that the nodes have, right or wrong."""
    node, visited = source, [source]
    while True:
        route = find(tables.get(node, {}), address)
        if route is None:
            return Trace("no route", tuple(visited))
        if not route.hops:
            return Trace("delivered", tuple(visited))
        following = choose(node, route.hops, flow)
        if {following, "-".join(sorted((node, following)))} & set(down):
            return Trace("dead end", tuple(visited))
        if following in visited:
            return Trace("loop", (*visited, following))
        visited.append(following)
        node = following


def converge(before, after, order, source, address, flow="", down=frozenset()):
    """What happens to a packet while the nodes change tables one by one, in this order."""
    current = dict(before)
    traces = [forward(current, source, address, flow, down)]
    for node in order:
        current[node] = after.get(node, {})
        traces.append(forward(current, source, address, flow, down))
    return traces
