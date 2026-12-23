"""A routing laboratory: a network in a text file, its routes, its failures and its limits."""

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
