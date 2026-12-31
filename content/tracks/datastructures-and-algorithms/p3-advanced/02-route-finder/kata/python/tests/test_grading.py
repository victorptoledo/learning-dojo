import math
import random
from itertools import combinations, pairwise

import pytest
from routes import (
    grid_distance,
    minimum_spanning_tree,
    shortest_distances,
    shortest_path,
)
from time_limit import time_limit
from union_find import UnionFind

LIMIT = 5


def random_edges(rng, n, count, max_weight):
    return [(rng.randrange(n), rng.randrange(n), rng.randint(0, max_weight)) for _ in range(count)]


# ---- union-find ----


def test_union_find_matches_naive_labels():
    rng = random.Random(41)
    n = 60
    sets, label = UnionFind(n), list(range(n))
    for _ in range(2_000):
        a, b, c, d = (rng.randrange(n) for _ in range(4))
        assert sets.union(a, b) is (label[a] != label[b])
        label = [label[a] if name == label[b] else name for name in label]
        assert sets.connected(c, d) is (label[c] == label[d])
        assert sets.size(c) == label.count(label[c])
        assert sets.components == len(set(label))
    for outside in (n, -1):
        with pytest.raises(IndexError):
            sets.find(outside)


def test_union_find_stays_fast_on_a_chain():
    n = 200_000
    with time_limit(LIMIT):
        sets = UnionFind(n)
        for i in range(n - 1):
            sets.union(i, i + 1)
        assert sets.components == 1
        assert sets.size(0) == n
        assert all(sets.connected(0, i) for i in range(n))


# ---- grid ----


def test_grid_distances():
    assert grid_distance(["SE"]) == 1
    assert grid_distance(["S#E"]) == -1
    assert grid_distance(["S..", "##.", "E.."]) == 6
    assert grid_distance(["#S.", "...", "E.#"]) == 3
    for bad in (["S.."], ["..E"], []):
        with pytest.raises(ValueError):
            grid_distance(bad)


def test_a_large_maze_is_one_bfs():
    size = 700
    rows = ["." * size, "#" * (size - 1) + ".", "." * size, "." + "#" * (size - 1)] * (size // 4)
    rows[0] = "S" + rows[0][1:]
    rows[-2] = rows[-2][:-1] + "E"  # the end of a long snake
    with time_limit(LIMIT):
        assert grid_distance(rows) == size * (size - 1) // 2 - 1


# ---- shortest paths ----


def bellman_ford(n, edges, source):
    """Slow and simple."""
    distance = [math.inf] * n
    distance[source] = 0
    for _ in range(n):
        for a, b, weight in edges:
            distance[b] = min(distance[b], distance[a] + weight)
    return [-1 if d == math.inf else d for d in distance]


def cost(edges, path):
    """The cheapest way along the path; it fails when a step has no edge."""
    return sum(min(w for a, b, w in edges if (a, b) == step) for step in pairwise(path))


def test_distances_and_paths_match_bellman_ford():
    rng = random.Random(42)
    for _ in range(300):
        n = rng.randint(1, 9)
        edges = random_edges(rng, n, rng.randrange(20), 9)
        source, target = rng.randrange(n), rng.randrange(n)
        expected = bellman_ford(n, edges, source)
        assert shortest_distances(n, edges, source) == expected, (n, edges, source)
        path = shortest_path(n, edges, source, target)
        if expected[target] < 0:
            assert path == []
        else:
            assert (path[0], path[-1]) == (source, target)
            assert cost(edges, path) == expected[target], (path, edges)
    assert shortest_path(5, [], 3, 3) == [3]
    with pytest.raises(ValueError):
        shortest_distances(2, [(0, 1, -1)], 0)


def test_dijkstra_handles_a_large_graph():
    n = 40_000
    rng = random.Random(43)
    edges = [(i, i + 1, 1_000) for i in range(n - 1)]  # a slow road through everything
    edges += [(rng.randrange(n), rng.randrange(n), rng.randint(1, 100_000)) for _ in range(160_000)]
    with time_limit(LIMIT):
        distances = shortest_distances(n, edges, 0)
        path = shortest_path(n, edges, 0, n - 1)
    assert all(0 <= b <= a + 1_000 for a, b in pairwise(distances))
    assert (path[0], path[-1]) == (0, n - 1)


# ---- spanning trees ----


def slow_spanning_tree(n, edges):
    """Tries every choice of n - 1 edges."""
    best = -1
    for chosen in combinations(edges, n - 1):
        reached = {0}
        for _ in range(n):
            reached |= {x for a, b, _ in chosen if a in reached or b in reached for x in (a, b)}
        weight = sum(edge[2] for edge in chosen)
        if len(reached) == n and (best < 0 or weight < best):
            best = weight
    return best


def test_spanning_trees_match_trying_every_choice():
    rng = random.Random(44)
    for _ in range(200):
        n = rng.randint(1, 5)
        edges = random_edges(rng, n, rng.randrange(9), 20)
        before = edges.copy()
        assert minimum_spanning_tree(n, edges) == slow_spanning_tree(n, edges), (n, edges)
        assert edges == before, "the edges must not change"
    assert minimum_spanning_tree(0, []) == 0
    assert minimum_spanning_tree(2, []) == -1
    with pytest.raises(ValueError):
        minimum_spanning_tree(2, [(0, 1, -1)])


def test_kruskal_handles_a_large_graph():
    n = 40_000
    rng = random.Random(45)
    edges = [(i, rng.randrange(i), 1_000_000) for i in range(1, n)]
    edges += random_edges(rng, n, 160_000, 999_999)
    with time_limit(LIMIT):
        assert 0 < minimum_spanning_tree(n, edges) < 1_000_000 * (n - 1)
