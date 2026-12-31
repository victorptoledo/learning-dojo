import pytest
from errors import LostWriteError
from failover import Failover
from node import Node
from replicated_store import ReplicatedStore
from session import Session


def test_you_read_your_own_write_even_before_it_is_replicated():
    leader = Node("a1")
    store = ReplicatedStore([[leader, Node("a2"), Node("a3")]])
    ada = Session()
    assert store.put(ada, "profile:ada", "v1") == 1
    assert store.get(ada, "profile:ada") == "v1", "the followers are behind: ask the leader"
    assert store.get(Session(), "profile:ada") is None, "a new session may read a stale follower"
    assert store.lag("a2") == 1

    assert store.replicate(10) == 2, "one entry to each follower"
    assert store.lag("a2") == 0
    leader_reads = leader.reads
    assert store.get(ada, "profile:ada") == "v1"
    assert leader.reads == leader_reads, "a caught-up follower answers now"


def test_failover_promotes_the_most_advanced_follower_and_reports_what_was_lost():
    leader, f1, f2 = Node("a1"), Node("a2"), Node("a3")
    store = ReplicatedStore([[leader, f1, f2]])
    session = Session()
    store.put(session, "k", "1")
    store.put(session, "k", "2")
    store.replicate(1)  # a2 and a3 at 1
    f1.crash()
    store.replicate(1)  # a3 at 2
    store.put(session, "k", "3")  # only the leader has 3
    f1.restart()
    leader.crash()

    assert store.failover(0) == Failover(0, "a1", "a3", 2, 1)
    assert store.leader_of(0) == "a3"
    with pytest.raises(LostWriteError):
        store.get(session, "k")  # this session saw write 3, which is gone
    store.replicate(10)  # a2 catches up from the new leader
    assert store.get(Session(), "k") == "2"
