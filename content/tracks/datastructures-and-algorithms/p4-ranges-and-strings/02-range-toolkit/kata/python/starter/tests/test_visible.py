from range_toolkit import Fenwick, MaxTree, SparseMin, apply_range_adds


def test_range_adds():
    values = apply_range_adds(6, [(1, 4, 10), (3, 6, 5), (0, 1, -2)])
    assert values == [-2, 10, 10, 15, 5, 5]


def test_fenwick_sums_updates_and_search():
    f = Fenwick([3, 0, 4, 1, 5])
    assert (f.sum(0, 5), f.sum(2, 4), f.sum(3, 3)) == (13, 5, 0)
    f.add(1, 2)  # 3, 2, 4, 1, 5
    assert f.sum(0, 3) == 9
    assert f.first_reaching(3) == 0
    assert f.first_reaching(4) == 1
    assert f.first_reaching(15) == 4
    assert f.first_reaching(16) == -1


def test_sparse_min_and_max_tree():
    values = [5, 2, 8, 2, 9, 1]
    sparse = SparseMin(values)
    assert sparse.min(0, 4) == 2
    assert sparse.min(2, 6) == 1
    tree = MaxTree(values)
    assert tree.max(0, 6) == 9
    assert tree.arg_max(0, 4) == 2
    tree[0] = 9
    assert tree.arg_max(0, 6) == 0, "ties go to the first position"
