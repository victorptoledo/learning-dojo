"""A routing laboratory: a network in a text file, its routes, its failures and its limits."""

import heapq
from dataclasses import dataclass
from ipaddress import IPv4Network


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
