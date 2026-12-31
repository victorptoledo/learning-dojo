"""BFS on grids, Dijkstra on weighted graphs and Kruskal's minimum spanning tree."""

from collections.abc import Sequence

type Edge = tuple[int, int, int]
"""From, to and weight."""


def grid_distance(grid: Sequence[str]) -> int:
    """The fewest steps from S to E, or -1."""
    raise NotImplementedError("todo grid distance")


def shortest_distances(n: int, edges: Sequence[Edge], source: int) -> list[int]:
    """The length of the shortest path from the source to every node, or -1."""
    raise NotImplementedError("todo shortest distances")


def shortest_path(n: int, edges: Sequence[Edge], source: int, target: int) -> list[int]:
    """The nodes of one shortest path, or an empty list."""
    raise NotImplementedError("todo shortest path")


def minimum_spanning_tree(n: int, edges: Sequence[Edge]) -> int:
    """The total weight of a minimum spanning tree, or -1."""
    raise NotImplementedError("todo minimum spanning tree")
