import pytest
from quorum_store import QuorumStore
from replica import QuorumNotReachedError, Replica, Versioned


def cluster(w: int, r: int) -> tuple[QuorumStore, list[Replica]]:
    replicas = [Replica(f"r{i}") for i in range(3)]
    return QuorumStore(replicas, w, r), replicas


def test_overlap_is_w_plus_r_greater_than_n():
    overlaps = {(w, r): cluster(w, r)[0].overlapping() for w, r in [(2, 2), (3, 1), (1, 1), (1, 2)]}
    assert overlaps == {(2, 2): True, (3, 1): True, (1, 1): False, (1, 2): False}


def test_versions_grow_and_writes_reach_every_replica_that_is_up():
    store, replicas = cluster(2, 2)
    assert store.put("k", "a") == 1
    assert store.put("k", "b") == 2
    assert [replica.stored("k") for replica in replicas] == [Versioned("b", 2)] * 3


def test_a_write_succeeds_with_w_acknowledgements_and_fails_below():
    store, (r0, r1, r2) = cluster(2, 2)
    r0.up = False
    assert store.put("k", "a") == 1, "two of three acknowledge"
    r1.up = False
    with pytest.raises(QuorumNotReachedError):
        store.put("k", "b")
    assert r2.stored("k") == Versioned("b", 2), "a failed write is not rolled back"
    assert r0.stored("k") is None
    r0.up = r1.up = True
    assert store.put("k", "c") == 3, "failed writes still use up a version"


def test_overlapping_quorums_hide_a_failed_replica_and_repair_it():
    store, (r0, r1, _) = cluster(2, 2)
    r0.up = False
    store.put("cart", "2 books")
    r0.up = True
    r1.up = False
    assert store.get("cart") == "2 books", "r2 is in both quorums"
    assert r0.stored("cart") == Versioned("2 books", 1), "r0 was repaired"
    assert store.read_repairs() == 1


def test_without_overlap_a_read_can_be_stale():
    store, (r0, r1, r2) = cluster(1, 1)
    store.put("price", "10")
    r1.up = r2.up = False
    store.put("price", "12")
    r0.up = False
    r1.up = r2.up = True
    assert store.get("price") == "10", "W + R = 2 is not more than N = 3"


def test_a_read_asks_only_r_replicas_in_order():
    store, (r0, r1, r2) = cluster(3, 2)
    store.put("k", "v")
    store.get("k")
    assert (r0.reads, r1.reads, r2.reads) == (1, 1, 0), "two answers are enough"
    r0.up = False
    store.get("k")
    assert (r1.reads, r2.reads) == (2, 1), "the next replica replaces the one that is down"


def test_read_repair_fixes_only_stale_or_missing_answers():
    store, (r0, r1, r2) = cluster(1, 3)
    store.put("k", "old")
    r1.up = r2.up = False
    store.put("k", "new")
    r1.up = r2.up = True
    writes = r0.writes
    assert store.get("k") == "new"
    assert store.read_repairs() == 2
    assert r0.writes == writes, "r0 was already up to date"
    assert r2.stored("k") == Versioned("new", 2)
    store.get("k")
    assert store.read_repairs() == 2, "nothing left to repair"


def test_a_missing_key_reads_as_none_and_needs_no_repair():
    store, _ = cluster(2, 2)
    assert store.get("nothing") is None
    assert store.read_repairs() == 0


def test_a_read_fails_without_r_answers():
    store, (r0, r1, _) = cluster(1, 2)
    store.put("k", "v")
    r0.up = r1.up = False
    with pytest.raises(QuorumNotReachedError):
        store.get("k")


def test_impossible_quorums_are_refused():
    with pytest.raises(ValueError):
        QuorumStore([], 1, 1)
    for w, r in [(0, 1), (4, 1), (1, 0), (1, 4)]:
        with pytest.raises(ValueError):
            cluster(w, r)
