from collections import Counter

import pytest
from hash_ring import HashRing
from hashing import hash64

KEYS = [f"key-{i}" for i in range(20_000)]


def ring_of(virtual_nodes: int, *nodes: str) -> HashRing:
    ring = HashRing(virtual_nodes)
    for node in nodes:
        ring.add(node)
    return ring


def owners(ring: HashRing) -> dict[str, str]:
    return {key: ring.node_for(key) for key in KEYS}


def clockwise(key: str, nodes: list[str]) -> list[str]:
    """The nodes of a ring with one point each, in the order met from the key's point."""
    points = sorted((hash64(f"{node}#0"), node) for node in nodes)
    h = hash64(key)
    return [n for p, n in points if p >= h] + [n for p, n in points if p < h]


def test_invalid_rings_and_empty_rings_are_refused():
    with pytest.raises(ValueError):
        HashRing(0)
    ring = HashRing(10)
    with pytest.raises(RuntimeError):
        ring.node_for("k")
    for name in (" ", ""):
        with pytest.raises(ValueError):
            ring.add(name)


def test_with_one_point_per_node_the_owner_is_the_next_point_clockwise():
    ring = ring_of(1, "a", "b", "c")
    for i in range(200):
        assert ring.node_for(f"k{i}") == clockwise(f"k{i}", ["a", "b", "c"])[0], f"owner of k{i}"


def test_the_load_is_spread_evenly_with_virtual_nodes():
    counts = Counter(owners(ring_of(200, "n1", "n2", "n3", "n4")).values())
    assert len(counts) == 4
    for node, keys in counts.items():
        assert 0.18 < keys / len(KEYS) < 0.32, f"{node} owns {keys} keys"


def test_adding_a_node_moves_few_keys_and_only_to_the_new_node():
    ring = ring_of(200, "n1", "n2", "n3")
    before = owners(ring)
    ring.add("n4")
    after = owners(ring)
    moved = [key for key in KEYS if after[key] != before[key]]
    assert {after[key] for key in moved} == {"n4"}, "keys moved between old nodes"
    assert 0.15 < len(moved) / len(KEYS) < 0.35


def test_removing_a_node_moves_only_its_own_keys():
    ring = ring_of(200, "n1", "n2", "n3", "n4")
    before = owners(ring)
    ring.remove("n2")
    after = owners(ring)
    for key in KEYS:
        if before[key] == "n2":
            assert after[key] != "n2"
        else:
            assert after[key] == before[key], f"{key} should not move"
    assert ring.nodes() == ["n1", "n3", "n4"]


def test_adding_twice_and_removing_unknown_nodes_change_nothing():
    ring = ring_of(100, "n2", "n1")
    before = owners(ring)
    ring.add("n1")
    ring.remove("ghost")
    assert owners(ring) == before
    ring.nodes().append("x")
    assert ring.nodes() == ["n1", "n2"], "callers cannot change the ring through nodes()"
    ring.remove("n1")
    ring.remove("n2")
    with pytest.raises(RuntimeError):
        ring.node_for("k")


def test_replicas_are_the_next_distinct_nodes_clockwise():
    ring = ring_of(50, "n1", "n2", "n3", "n4", "n5")
    for i in range(500):
        replicas = ring.nodes_for(f"item-{i}", 3)
        assert len(replicas) == 3
        assert len(set(replicas)) == 3, "replicas must be distinct"
        assert replicas[0] == ring.node_for(f"item-{i}"), "the owner comes first"
    assert len(ring.nodes_for("x", 9)) == 5, "never more than the nodes there are"
    assert ring.nodes_for("x", 0) == []
    with pytest.raises(ValueError):
        ring.nodes_for("x", -1)


def test_replicas_follow_the_ring_order():
    ring = ring_of(1, "a", "b", "c", "d")
    for i in range(50):
        assert ring.nodes_for(f"key-{i}", 3) == clockwise(f"key-{i}", ["a", "b", "c", "d"])[:3]
