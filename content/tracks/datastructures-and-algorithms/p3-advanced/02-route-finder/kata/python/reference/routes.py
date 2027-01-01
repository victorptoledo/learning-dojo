"""BFS on grids, Dijkstra on weighted graphs and Kruskal's minimum spanning tree."""

import heapq
import math
from collections import deque
from collections.abc import Sequence

from union_find import UnionFind

type Edge = tuple[int, int, int]
"""From, to and weight."""


def grid_distance(grid: Sequence[str]) -> int:
    """The fewest steps from S to E, or -1."""
    # a wall around the grid saves every test for its borders
    width = len(grid[0]) + 2 if grid else 2
    cells = "#" * width + "".join(f"#{row}#" for row in grid) + "#" * width
    start, end = cells.find("S"), cells.find("E")
    if start < 0 or end < 0:
        raise ValueError("the grid needs an S and an E")
    seen = bytearray(cell == "#" for cell in cells)
    seen[start] = True
    queue = deque([(start, 0)])
    while queue:
        cell, steps = queue.popleft()
        if cell == end:
            return steps
        for following in (cell + 1, cell - 1, cell + width, cell - width):
            if not seen[following]:
                seen[following] = True
                queue.append((following, steps + 1))
    return -1


def shortest_distances(n: int, edges: Sequence[Edge], source: int) -> list[int]:
    """The length of the shortest path from the source to every node, or -1."""
    distance, _ = _dijkstra(n, edges, source)
    return [-1 if d == math.inf else int(d) for d in distance]


def shortest_path(n: int, edges: Sequence[Edge], source: int, target: int) -> list[int]:
    """The nodes of one shortest path, or an empty list."""
    distance, previous = _dijkstra(n, edges, source)
    if distance[target] == math.inf:
        return []
    path = [target]
    while path[-1] != source:
        path.append(previous[path[-1]])
    return path[::-1]


def minimum_spanning_tree(n: int, edges: Sequence[Edge]) -> int:
    """The total weight of a minimum spanning tree, or -1."""
    _check_weights(edges)
    sets = UnionFind(n)
    total = 0
    for a, b, weight in sorted(edges, key=lambda edge: edge[2]):
        if sets.union(a, b):
            total += weight
    return total if sets.components <= 1 else -1


def _check_weights(edges: Sequence[Edge]) -> None:
    if any(weight < 0 for _, _, weight in edges):
        raise ValueError("a weight cannot be negative")


def _dijkstra(n: int, edges: Sequence[Edge], source: int) -> tuple[list[float], dict[int, int]]:
    _check_weights(edges)
    graph: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for start, to, weight in edges:
        graph[start].append((to, weight))
    distance = [math.inf] * n
    distance[source] = 0
    previous: dict[int, int] = {}
    queue = [(0, source)]
    while queue:
        so_far, node = heapq.heappop(queue)
        if so_far > distance[node]:
            continue  # an outdated entry: a shorter path was found
        for to, weight in graph[node]:
            candidate = so_far + weight
            if candidate < distance[to]:
                distance[to] = candidate
                previous[to] = node
                heapq.heappush(queue, (candidate, to))
    return distance, previous
