"""Stage 3 contract: a Bloom filter per table, so most reads of absent keys touch no table."""

from lsm import LSM, Bloom


def test_the_filter_is_sized_from_the_items_and_the_rate():
    assert (Bloom(100, 0.01).m, Bloom(100, 0.01).k) == (959, 7)
    assert (Bloom(1000, 0.001).m, Bloom(1000, 0.001).k) == (14378, 10)
    assert len(Bloom(100, 0.01).bits) == 120


def test_no_false_negatives():
    bloom = Bloom(500, 0.01)
    keys = [f"user:{i}".encode() for i in range(500)]
    for key in keys:
        bloom.add(key)
    assert all(bloom.might_contain(key) for key in keys)


def test_false_positives_stay_near_the_rate():
    bloom = Bloom(1000, 0.01)
    for i in range(1000):
        bloom.add(f"in:{i}".encode())
    false = sum(bloom.might_contain(f"out:{i}".encode()) for i in range(10_000))
    assert false < 250


def tree_with_tables(n_tables=5):
    tree = LSM(memtable_limit=10)
    for i in range(10 * n_tables):
        tree.put(f"key{i:04}".encode(), b"v")
    return tree


def test_reads_of_absent_keys_skip_the_tables():
    tree = tree_with_tables()
    assert len(tree.tables) == 5
    for i in range(100):
        assert tree.get(f"missing{i}".encode()) is None
    assert tree.bloom_skips >= 490
    assert tree.table_reads <= 10


def test_a_present_key_reads_one_table():
    tree = tree_with_tables()
    assert tree.get(b"key0003") == b"v"
    assert tree.table_reads == 1
    assert tree.bloom_skips >= 3
