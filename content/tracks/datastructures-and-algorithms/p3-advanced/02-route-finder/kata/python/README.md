# Route Finder (Python)

Shortest paths and connectivity, the way routing services, network tools and map software use
them. You write `UnionFind` and the four functions of `routes.py`. `heapq`, `deque` and the
rest of the standard library are allowed.

## `UnionFind(n)`

Elements `0` to `n - 1`, each in its own set at first.

| Method | Does |
| --- | --- |
| `find(x)` | the representative of x's set, with **path compression** |
| `union(a, b)` | merges the two sets, the smaller under the larger (**union by size**); `False` if they were already one set |
| `connected(a, b)` | whether a and b are in the same set |
| `size(x)` | the number of elements in x's set |
| `components` (property) | the number of sets |

An element outside `0..n-1` raises `IndexError`, also a negative one (which a list would
accept). The hidden tests run 200,000 unions shaped so that a union-find without either
optimisation builds a chain 200,000 long.

## `routes.py`

Edges are tuples `(from, to, weight)` with nodes `0..n-1`. A **negative weight** raises
`ValueError`.

| Method | Returns |
| --- | --- |
| `grid_distance(grid)` | the fewest steps (up, down, left, right) from `S` to `E` in a grid (a list of strings of the same length) of `.` (open), `#` (wall), `S` and `E`; `-1` if `E` cannot be reached. A grid without `S` or `E` raises `ValueError`. |
| `shortest_distances(n, edges, source)` | the length of the shortest **directed** path from `source` to every node, `-1` where there is none |
| `shortest_path(n, edges, source, target)` | the nodes of one shortest directed path, `source` first; only `source` when they are equal, empty when there is no path |
| `minimum_spanning_tree(n, edges)` | the total weight of a minimum spanning tree with the edges taken as **undirected**; `-1` if the graph is not connected; `0` for `n <= 1` |

```text
grid  S.#.      distance = 6
      .##E      (down, down, right, right, right, up)
      ....
```

- `grid_distance` is a **BFS**: every step costs 1.
- `shortest_distances` and `shortest_path` are **Dijkstra** with a priority queue of
  `(distance, node)`; skip entries whose distance is older than the best known one ("lazy
  deletion"). For the path, remember the previous node of every improved distance.
- `minimum_spanning_tree` is **Kruskal**: sort the edges by weight and keep each edge whose
  ends are not yet connected, using your `UnionFind`.

The hidden tests compare with slow references on small random graphs, then use 40,000 nodes and
200,000 edges, and a 700 × 700 grid.
