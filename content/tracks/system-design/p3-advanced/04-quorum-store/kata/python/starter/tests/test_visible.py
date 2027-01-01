from quorum_store import QuorumStore
from replica import Replica


def test_a_value_written_with_a_quorum_can_be_read():
    store = QuorumStore([Replica("r0"), Replica("r1"), Replica("r2")], 2, 2)
    assert store.overlapping()
    store.put("cart:1", "book")
    assert store.get("cart:1") == "book"
