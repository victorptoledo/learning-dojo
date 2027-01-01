import random
from itertools import accumulate

import pytest
from range_toolkit import Fenwick, MaxTree, SparseMin, apply_range_adds
from time_limit import time_limit

LIMIT = 5


def random_range(rng, n, least=0):
    lo = rng.randint(0, n - least)
    return lo, rng.randint(lo + least, n)


# ---- correctness against loops ----


def test_range_adds_match_a_loop():
    rng = random.Random(1)
    for _ in range(200):
        n = rng.randrange(12)
        updates = [(*random_range(rng, n), rng.randint(-10, 10)) for _ in range(rng.randrange(8))]
        expected = [sum(delta for lo, hi, delta in updates if lo <= i < hi) for i in range(n)]
        assert apply_range_adds(n, updates) == expected, (n, updates)
    assert apply_range_adds(0, [(0, 0, 7)]) == []


def test_fenwick_matches_a_plain_list():
    rng = random.Random(2)
    for _ in range(200):
        n = rng.randrange(20)
        plain = [rng.randint(-9, 9) for _ in range(n)]
        f = Fenwick(plain)
        plain = plain.copy()
        assert len(f) == n
        for _ in range(40):
            if n and rng.randrange(2):
                i, value = rng.randrange(n), rng.randint(-9, 9)
                if rng.randrange(2):
                    f[i] = value
                    plain[i] = value
                else:
                    f.add(i, value)
                    plain[i] += value
                assert f[i] == plain[i]
            lo, hi = random_range(rng, n)
            assert f.sum(lo, hi) == sum(plain[lo:hi]), (plain, lo, hi)


def test_the_constructor_copies_its_values():
    values = [1, 2, 3]
    f, sparse, tree = Fenwick(values), SparseMin(values), MaxTree(values)
    values[:] = [100, -100, 3]
    assert (f.sum(0, 3), f[0], f.first_reaching(2)) == (6, 1, 1)
    assert sparse.min(0, 3) == 1
    assert tree.max(0, 3) == 3


def test_search_by_prefix_matches_a_scan():
    rng = random.Random(3)
    for _ in range(300):
        plain = [rng.randrange(6) for _ in range(rng.randint(1, 40))]
        f = Fenwick(plain)
        for _ in range(10):
            i = rng.randrange(len(plain))
            f[i] = plain[i] = rng.randrange(6)
            target = rng.randint(1, sum(plain) + 3)
            reached = [p for p, total in enumerate(accumulate(plain)) if total >= target]
            assert f.first_reaching(target) == (reached[0] if reached else -1), (plain, target)
    assert Fenwick([]).first_reaching(1) == -1
    assert Fenwick([0, 0, 0, 0, 0, 0, 1]).first_reaching(1) == 6, "zeros are skipped"


def test_search_by_prefix_needs_a_positive_target_and_no_negative_values():
    f = Fenwick([2, -1, 4])
    with pytest.raises(RuntimeError):
        f.first_reaching(1)
    f[1] = 0
    assert f.first_reaching(3) == 2
    with pytest.raises(ValueError):
        f.first_reaching(0)
    f.add(2, -10)
    with pytest.raises(RuntimeError):
        f.first_reaching(1)
    f.add(2, 10)
    assert f.first_reaching(1) == 0


def test_sparse_min_and_max_tree_match_loops():
    rng = random.Random(4)
    for _ in range(200):
        n = rng.randint(1, 30)
        plain = [rng.randint(-6, 6) for _ in range(n)]  # small values: many ties
        sparse, tree = SparseMin(plain), MaxTree(plain)
        for _ in range(30):
            lo, hi = random_range(rng, n, least=1)
            assert sparse.min(lo, hi) == min(plain[lo:hi]), (plain, lo, hi)
        plain = plain.copy()
        for _ in range(30):
            if rng.randrange(2):
                i = rng.randrange(n)
                tree[i] = plain[i] = rng.randint(-6, 6)
            lo, hi = random_range(rng, n, least=1)
            assert tree.max(lo, hi) == max(plain[lo:hi]), (plain, lo, hi)
            assert tree.arg_max(lo, hi) == plain.index(max(plain[lo:hi]), lo), (plain, lo, hi)


def test_bad_ranges_and_indexes_are_refused():
    values = [4, 5, 6]
    f, sparse, tree = Fenwick(values), SparseMin(values), MaxTree(values)
    for lo, hi in ((-1, 2), (0, 4), (2, 1)):
        for ask in (f.sum, sparse.min, tree.arg_max):
            with pytest.raises(IndexError):
                ask(lo, hi)
        with pytest.raises(IndexError):
            apply_range_adds(3, [(lo, hi, 1)])
    for outside in (3, -1):
        with pytest.raises(IndexError):
            f.add(outside, 1)
        with pytest.raises(IndexError):
            f[outside] = 1
        with pytest.raises(IndexError):
            f[outside]
        with pytest.raises(IndexError):
            tree[outside] = 1
    for ask in (sparse.min, tree.max):
        with pytest.raises(ValueError):
            ask(1, 1)
    with pytest.raises(ValueError):
        apply_range_adds(-1, [])
    assert f.sum(1, 1) == 0
    assert f.sum(0, 3) == 15, "nothing above changed the values"


# ---- scale ----


def test_many_range_adds():
    n = 50_000
    rng = random.Random(5)
    updates = [(rng.randrange(n // 10), n - rng.randrange(n // 10), 1) for _ in range(n)]
    with time_limit(LIMIT):
        assert apply_range_adds(n, updates)[n // 2] == n


def test_fenwick_with_many_values():
    n = 200_000
    rng = random.Random(6)
    f = Fenwick(rng.choices(range(101), k=n))
    with time_limit(LIMIT):
        for _ in range(20_000):
            f.add(rng.randrange(n), rng.randrange(10))
            lo = rng.randrange(n // 2)
            assert f.sum(lo, lo + n // 2) > 0
            assert f.first_reaching(rng.randint(1, 9_000_000)) >= 0  # the total is about 10 million


def test_sparse_min_with_many_values():
    n = 100_000
    rng = random.Random(7)
    values = rng.sample(range(10 * n), n)
    with time_limit(LIMIT):
        sparse = SparseMin(values)
        for _ in range(200_000):
            lo = rng.randrange(n // 2)
            assert sparse.min(lo, lo + n // 2) <= values[lo]


def test_max_tree_with_many_values():
    n = 100_000
    rng = random.Random(8)
    values = rng.sample(range(10 * n), n)
    with time_limit(LIMIT):
        tree = MaxTree(values)
        for _ in range(20_000):
            tree[rng.randrange(n)] = rng.randrange(10 * n)
            lo = rng.randrange(n // 2)
            assert lo <= tree.arg_max(lo, lo + n // 2) < lo + n // 2
