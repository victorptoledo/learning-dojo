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
    raise NotImplementedError("todo: read the three kinds of line")


def neighbours(topology, node, down=frozenset()):
    """The cost to each neighbour. `down` has names of nodes and links that do not work."""
    raise NotImplementedError("todo: both ends and the link must be up")


def islands(topology, down=frozenset()):
    """The groups of nodes that can reach each other: sorted lists, in order."""
    raise NotImplementedError("todo: walk from each node that was not visited yet")


def weak_points(topology):
    """The nodes and links whose failure divides the others."""
    raise NotImplementedError("todo: try each one")
