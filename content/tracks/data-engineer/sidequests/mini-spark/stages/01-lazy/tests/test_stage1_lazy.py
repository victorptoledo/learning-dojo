"""Stage 1 contract: datasets are plans over partitions, run only by actions."""

import pytest

from engine import Context


def test_parallelize_splits_into_contiguous_partitions():
    ctx = Context()
    ds = ctx.parallelize(range(10), 3)
    assert ds.num_partitions == 3
    assert ds.glom() == [[0, 1, 2], [3, 4, 5], [6, 7, 8, 9]]
    assert ctx.parallelize([], 2).glom() == [[], []]
    with pytest.raises(ValueError):
        ctx.parallelize([1], 0)


def test_transformations_are_lazy():
    ctx = Context()
    calls = []
    ds = (
        ctx.parallelize(range(6), 2)
        .map(lambda x: calls.append(x) or x * 10)
        .filter(lambda x: x > 10)
    )
    assert calls == [] and ctx.jobs == 0 and ctx.tasks == 0
    assert ds.collect() == [20, 30, 40, 50]
    assert sorted(calls) == [0, 1, 2, 3, 4, 5]
    assert (ctx.jobs, ctx.tasks) == (1, 2)


def test_flat_map_and_count():
    ctx = Context()
    lines = ctx.parallelize(["to be or", "not to be", ""], 2)
    words = lines.flat_map(str.split)
    assert words.collect() == ["to", "be", "or", "not", "to", "be"]
    assert words.count() == 6
    assert ctx.jobs == 2


def test_the_plan_lists_every_transformation():
    ctx = Context()
    ds = ctx.parallelize([1], 4).map(str).filter(bool).flat_map(list)
    assert ds.explain() == ["parallelize(4)", "map", "filter", "flat_map"]
    assert ctx.parallelize([1], 4).explain() == ["parallelize(4)"]


def test_take_runs_only_the_partitions_it_needs():
    ctx = Context()
    ds = ctx.parallelize(range(100), 10).map(lambda x: x + 1)
    assert ds.take(3) == [1, 2, 3]
    assert (ctx.jobs, ctx.tasks) == (1, 1)
    assert ds.take(25) == list(range(1, 26))
    assert ctx.tasks == 1 + 3
    assert ds.take(0) == []
    assert ds.take(1000) == list(range(1, 101))


def test_without_cache_every_action_recomputes():
    ctx = Context()
    calls = []
    ds = ctx.parallelize(range(4), 2).map(lambda x: calls.append(x) or x)
    ds.count()
    ds.count()
    assert len(calls) == 8


def test_cache_keeps_computed_partitions():
    ctx = Context()
    calls = []
    ds = ctx.parallelize(range(4), 2).map(lambda x: calls.append(x) or x).cache()
    assert ds.take(1) == [0]
    assert len(calls) == 2
    assert ds.collect() == [0, 1, 2, 3]
    assert ds.count() == 4
    assert len(calls) == 4
    assert ds.map(lambda x: -x).collect() == [0, -1, -2, -3]
    assert len(calls) == 4


def test_datasets_are_immutable():
    ctx = Context()
    base = ctx.parallelize([1, 2, 3], 1)
    doubled = base.map(lambda x: 2 * x)
    assert base.collect() == [1, 2, 3]
    assert doubled.collect() == [2, 4, 6]
