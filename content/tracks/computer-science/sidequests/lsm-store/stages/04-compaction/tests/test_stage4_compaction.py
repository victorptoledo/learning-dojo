"""Stage 4 contract: snapshots, and a compaction that keeps exactly what readers can still see."""

from lsm import LSM, keep_versions


def test_a_snapshot_reads_the_past():
    tree = LSM(memtable_limit=100)
    tree.put(b"k", b"v1")
    snap = tree.snapshot()
    tree.put(b"k", b"v2")
    tree.delete(b"k")
    assert tree.get(b"k") is None
    assert tree.get(b"k", snapshot=snap) == b"v1"
    tree.flush()
    assert tree.get(b"k", snapshot=snap) == b"v1"
    assert tree.get(b"k", snapshot=0) is None


def test_keep_versions():
    versions = [(9, b"c"), (5, b"b"), (2, b"a")]
    assert keep_versions(versions, set()) == [(9, b"c")]
    assert keep_versions(versions, {6}) == [(9, b"c"), (5, b"b")]
    assert keep_versions(versions, {3, 6, 10}) == [(9, b"c"), (5, b"b"), (2, b"a")]
    assert keep_versions(versions, {1}) == [(9, b"c")]
    assert keep_versions([(4, None), (2, b"a")], set()) == []
    assert keep_versions([(4, None), (2, b"a")], {3}) == [(4, None), (2, b"a")]
    assert keep_versions([(7, b"x"), (4, None), (2, b"a")], {5}) == [(7, b"x")]


def build():
    tree = LSM(memtable_limit=2)
    tree.put(b"a", b"1")
    tree.put(b"b", b"1")
    tree.put(b"a", b"2")
    tree.delete(b"b")
    tree.put(b"c", b"1")
    tree.flush()
    return tree


def test_compaction_merges_tables_and_drops_dead_versions():
    tree = build()
    assert len(tree.tables) == 3
    tree.compact()
    assert len(tree.tables) == 1 and tree.compactions == 1
    table, _ = tree.tables[0]
    assert table.scan() == [(b"a", 3, b"2"), (b"c", 5, b"1")]
    assert tree.scan() == [(b"a", b"2"), (b"c", b"1")]


def test_compaction_keeps_what_a_snapshot_needs_until_it_is_released():
    tree = LSM(memtable_limit=2)
    tree.put(b"a", b"1")
    tree.put(b"b", b"1")
    snap = tree.snapshot()
    tree.put(b"a", b"2")
    tree.delete(b"b")
    tree.compact()
    assert tree.get(b"a", snapshot=snap) == b"1"
    assert tree.get(b"b", snapshot=snap) == b"1"
    assert tree.get(b"b") is None
    tree.release(snap)
    tree.compact()
    tree.put(b"z", b"z")
    tree.put(b"y", b"y")
    tree.compact()
    table, _ = tree.tables[0]
    assert [(k, v) for k, _, v in table.scan()] == [
        (b"a", b"2"),
        (b"y", b"y"),
        (b"z", b"z"),
    ]


def test_reads_after_compaction_match_reads_before():
    tree = LSM(memtable_limit=3)
    for i in range(60):
        tree.put(f"k{i % 17}".encode(), f"v{i}".encode())
        if i % 7 == 0:
            tree.delete(f"k{(i * 3) % 17}".encode())
    before = tree.scan()
    tree.flush()
    tree.compact()
    assert tree.scan() == before
    assert len(tree.tables) == 1
