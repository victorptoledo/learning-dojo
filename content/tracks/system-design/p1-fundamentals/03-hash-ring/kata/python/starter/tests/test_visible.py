from hash_ring import HashRing


def test_a_single_node_owns_every_key():
    ring = HashRing(10)
    ring.add("cache-a")
    assert ring.node_for("user:42") == "cache-a"
    assert ring.node_for("user:43") == "cache-a"


def test_the_same_key_always_lands_on_the_same_node():
    ring = HashRing(50)
    for node in ("cache-a", "cache-b", "cache-c"):
        ring.add(node)
    assert ring.node_for("session:7") == ring.node_for("session:7")
