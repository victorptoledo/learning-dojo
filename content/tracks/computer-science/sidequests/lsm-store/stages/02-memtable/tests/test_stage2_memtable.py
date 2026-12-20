"""Stage 2 contract: writes go to a memtable, which flushes to tables; reads check newest first."""

from lsm import LSM


def test_put_get_and_overwrite():
    tree = LSM(memtable_limit=100)
    tree.put(b"a", b"1")
    tree.put(b"a", b"2")
    assert tree.get(b"a") == b"2"
    assert tree.get(b"b") is None
    assert tree.seq == 2


def test_the_memtable_flushes_at_its_limit():
    tree = LSM(memtable_limit=3)
    for key in (b"a", b"b", b"a"):
        tree.put(key, b"x")
    assert tree.flushes == 0 and len(tree.memtable) == 2
    tree.put(b"c", b"y")
    assert tree.flushes == 1 and tree.memtable == {} and len(tree.tables) == 1


def test_reads_find_the_newest_version_across_tables():
    tree = LSM(memtable_limit=2)
    tree.put(b"k", b"v1")
    tree.put(b"x", b"-")
    tree.put(b"k", b"v2")
    tree.put(b"y", b"-")
    tree.put(b"k", b"v3")
    assert len(tree.tables) == 2
    assert tree.get(b"k") == b"v3"
    tree.flush()
    assert tree.get(b"k") == b"v3"


def test_a_delete_hides_older_versions():
    tree = LSM(memtable_limit=2)
    tree.put(b"k", b"v1")
    tree.put(b"x", b"-")
    tree.delete(b"k")
    assert tree.get(b"k") is None
    tree.flush()
    assert tree.get(b"k") is None
    tree.put(b"k", b"back")
    assert tree.get(b"k") == b"back"


def test_scan_merges_everything_in_key_order():
    tree = LSM(memtable_limit=3)
    for i in range(10):
        tree.put(f"k{i}".encode(), f"v{i}".encode())
    tree.delete(b"k3")
    tree.put(b"k5", b"new")
    assert tree.scan() == [
        (f"k{i}".encode(), b"new" if i == 5 else f"v{i}".encode())
        for i in range(10)
        if i != 3
    ]
    assert tree.scan(b"k2", b"k6") == [(b"k2", b"v2"), (b"k4", b"v4"), (b"k5", b"new")]


def test_flushing_an_empty_memtable_does_nothing():
    tree = LSM()
    tree.flush()
    assert (tree.flushes, tree.tables) == (0, [])
