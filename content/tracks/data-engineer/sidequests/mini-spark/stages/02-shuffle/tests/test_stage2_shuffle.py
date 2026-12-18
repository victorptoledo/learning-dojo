"""Stage 2 contract: shuffles move rows by key, with a map-side combine where it helps."""

import zlib
from collections import Counter

from engine import Context, partition_for

TEXT = ["the cat sat", "the cat ran", "a dog sat", "the end", "the cat", "a cat"]


def words(ctx, partitions=2):
    return ctx.parallelize(TEXT, partitions).flat_map(str.split).map(lambda w: (w, 1))


def test_partition_for_is_a_stable_hash():
    assert partition_for("cat", 7) == zlib.crc32(b"'cat'") % 7
    assert partition_for(("a", 1), 3) == zlib.crc32(b"('a', 1)") % 3
    assert all(0 <= partition_for(k, 4) < 4 for k in range(100))


def test_word_count():
    ctx = Context()
    counts = words(ctx).reduce_by_key(lambda a, b: a + b, 3)
    assert counts.num_partitions == 3
    assert sorted(counts.collect()) == sorted(Counter(" ".join(TEXT).split()).items())


def test_every_key_lands_in_its_partition_once():
    ctx = Context()
    parts = words(ctx, 3).reduce_by_key(lambda a, b: a + b, 4).glom()
    for i, part in enumerate(parts):
        for key, _ in part:
            assert partition_for(key, 4) == i
    keys = [k for part in parts for k, _ in part]
    assert len(keys) == len(set(keys))


def test_shuffles_are_lazy_and_written_once():
    ctx = Context()
    counts = words(ctx).reduce_by_key(lambda a, b: a + b)
    assert ctx.shuffle_records == 0
    counts.collect()
    written = ctx.shuffle_records
    counts.collect()
    assert ctx.shuffle_records == written


def test_reduce_by_key_combines_before_the_shuffle():
    ctx = Context()
    words(ctx).reduce_by_key(lambda a, b: a + b).collect()
    combined = ctx.shuffle_records
    ctx2 = Context()
    words(ctx2).group_by_key().collect()
    assert ctx2.shuffle_records == 15
    assert combined == 6 + 4


def test_group_by_key_keeps_values_in_order():
    ctx = Context()
    pairs = ctx.parallelize([("a", 1), ("b", 2), ("a", 3), ("a", 4), ("b", 5)], 2)
    assert sorted(pairs.group_by_key(1).collect()) == [("a", [1, 3, 4]), ("b", [2, 5])]


def test_partition_by_and_the_plan():
    ctx = Context()
    pairs = ctx.parallelize([(i % 5, i) for i in range(20)], 4)
    moved = pairs.partition_by(2)
    assert moved.explain() == ["parallelize(4)", "partition_by(2)"]
    assert sorted(moved.collect()) == sorted(pairs.collect())
    reduced = pairs.map(lambda kv: kv).reduce_by_key(max)
    assert reduced.explain() == ["parallelize(4)", "map", "reduce_by_key(4)"]
    assert sorted(reduced.collect()) == [(0, 15), (1, 16), (2, 17), (3, 18), (4, 19)]
