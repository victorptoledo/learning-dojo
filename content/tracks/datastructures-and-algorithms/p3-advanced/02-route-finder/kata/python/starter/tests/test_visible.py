from routes import (
    grid_distance,
    minimum_spanning_tree,
    shortest_distances,
    shortest_path,
)
from union_find import UnionFind


def test_union_find_merges_sets():
    sets = UnionFind(4)
    assert sets.union(0, 1)
    assert sets.connected(0, 1)
    assert sets.components == 3


def test_small_graphs():
    assert grid_distance(["S.#.", ".##E", "...."]) == 6
    edges = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1)]
    assert shortest_distances(4, edges, 0) == [0, 3, 1, 4]
    assert shortest_path(4, edges, 0, 3) == [0, 2, 1, 3]
    assert minimum_spanning_tree(4, edges) == 4
