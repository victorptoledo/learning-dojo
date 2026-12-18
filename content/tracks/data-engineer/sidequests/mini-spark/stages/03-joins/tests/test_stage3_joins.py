"""Stage 3 contract: broadcast and shuffle joins, and salting a skewed key."""

import random

import pytest

from engine import Context

ORDERS = [("ana", 30), ("bob", 10), ("ana", 5), ("eve", 99), ("carla", 7)]
USERS = [("ana", "PT"), ("bob", "BR"), ("carla", "PT"), ("dan", "ES")]


def test_a_small_side_is_broadcast():
    ctx = Context()
    orders, users = ctx.parallelize(ORDERS, 2), ctx.parallelize(USERS, 2)
    joined = orders.join(users)
    assert ctx.last_join == "broadcast"
    assert sorted(joined.collect()) == [
        ("ana", (5, "PT")),
        ("ana", (30, "PT")),
        ("bob", (10, "BR")),
        ("carla", (7, "PT")),
    ]
    assert ctx.shuffle_records == 0
    assert joined.num_partitions == 2


def test_a_large_side_is_shuffled():
    ctx = Context()
    orders, users = ctx.parallelize(ORDERS, 2), ctx.parallelize(USERS, 3)
    joined = orders.join(users, broadcast_threshold=3)
    assert ctx.last_join == "shuffle"
    assert joined.num_partitions == 3
    assert sorted(joined.collect()) == sorted(orders.join(users).collect())
    assert ctx.shuffle_records == len(ORDERS) + len(USERS)
    assert joined.explain()[-1] == "shuffle_join(inner)"


@pytest.mark.parametrize("threshold", [10, 0])
def test_left_join_keeps_unmatched_rows(threshold):
    ctx = Context()
    orders, users = ctx.parallelize(ORDERS, 2), ctx.parallelize(USERS, 2)
    joined = sorted(
        orders.join(users, how="left", broadcast_threshold=threshold).collect()
    )
    assert ("eve", (99, None)) in joined and len(joined) == 5


def test_duplicate_keys_multiply():
    ctx = Context()
    left = ctx.parallelize([("k", 1), ("k", 2)], 1)
    right = ctx.parallelize([("k", "a"), ("k", "b"), ("k", "c")], 1)
    assert len(left.join(right).collect()) == 6
    assert len(left.join(right, broadcast_threshold=0).collect()) == 6
    with pytest.raises(ValueError):
        left.join(right, how="outer")


def skewed(ctx):
    rng = random.Random(1)
    left = [
        ("hot" if rng.random() < 0.9 else f"k{rng.randrange(50)}", i)
        for i in range(400)
    ]
    right = [("hot", "H")] + [(f"k{i}", i) for i in range(50)]
    return ctx.parallelize(left, 8), ctx.parallelize(right, 4)


def test_partition_sizes_show_the_skew():
    ctx = Context()
    left, right = skewed(ctx)
    plain = left.join(right, broadcast_threshold=0)
    sizes = plain.partition_sizes()
    assert sum(sizes) == 400 and max(sizes) > 350


def test_salting_spreads_the_hot_key():
    ctx = Context()
    left, right = skewed(ctx)
    salted = left.salted_join(right, 8)
    assert sorted(salted.collect()) == sorted(
        left.join(right, broadcast_threshold=0).collect()
    )
    assert max(salted.partition_sizes()) < 100
    with pytest.raises(ValueError):
        left.salted_join(right, 0)
