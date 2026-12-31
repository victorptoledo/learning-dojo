import itertools

import pytest
from errors import LeaderUnavailableError, LostWriteError
from failover import Failover
from hashing import hash64
from node import Node
from replicated_store import ReplicatedStore
from session import Session, Token


def nodes(names: str) -> list[Node]:
    return [Node(name) for name in names.split()]


def one_partition(names: str) -> tuple[ReplicatedStore, list[Node]]:
    group = nodes(names)
    return ReplicatedStore([group]), group


def key_in(store: ReplicatedStore, partition: int) -> str:
    keys = (f"key-{i}" for i in itertools.count())
    return next(key for key in keys if store.partition_for(key) == partition)


def test_the_constructor_rejects_empty_and_repeated_nodes():
    for partitions in ([], [nodes("a"), []], [nodes("a b"), nodes("c a")]):
        with pytest.raises(ValueError):
            ReplicatedStore(partitions)


def test_keys_go_to_the_leader_of_their_partition():
    partitions = [nodes("a1 a2"), nodes("b1 b2"), nodes("c1 c2")]
    store = ReplicatedStore(partitions)
    session = Session()
    expected = [0, 0, 0]
    for i in range(60):
        key = f"user:{i}"
        partition = store.partition_for(key)
        assert partition == hash64(key) % 3
        expected[partition] += 1
        assert store.put(session, key, f"v{i}") == expected[partition], "positions per partition"
    assert [leader.position for leader, _ in partitions] == expected
    assert [follower.position for _, follower in partitions] == [0, 0, 0], "only replicate ships"
    assert store.leader_of(1) == "b1"
    assert store.epoch_of(2) == 1
    for partition in (3, -1):
        with pytest.raises(ValueError):
            store.leader_of(partition)
        with pytest.raises(ValueError):
            store.epoch_of(partition)


def test_replicate_ships_entries_in_order_up_to_the_limit():
    store, (_, _, c) = one_partition("a b c")
    session = Session()
    for i in range(1, 6):
        store.put(session, f"k{i}", f"v{i}")
    assert store.lag("b") == 5
    assert store.lag("a") == 0, "the leader is never behind itself"
    with pytest.raises(ValueError):
        store.replicate(0)
    with pytest.raises(ValueError):
        store.lag("zed")
    assert store.replicate(2) == 4
    assert (store.lag("b"), store.lag("c")) == (3, 3)
    c.crash()
    assert store.replicate(10) == 3, "a follower that is down is skipped"
    assert store.lag("b") == 0
    c.restart()
    assert store.replicate(10) == 3
    assert store.replicate(10) == 0
    assert c.get("k5") == "v5"


def test_read_your_writes_picks_the_first_follower_that_has_the_write():
    store, (leader, b, c) = one_partition("a b c")
    ada = Session()
    store.put(ada, "k", "old")
    store.replicate(10)
    store.put(ada, "k", "new")
    b.crash()
    store.replicate(10)  # only c has "new"
    b.restart()
    assert store.get(ada, "k") == "new"
    assert (leader.reads, b.reads, c.reads) == (0, 0, 1), "c is the first one with the write"
    assert store.get(Session(), "k") == "old", "a fresh session takes the first follower, b"
    assert b.reads == 1
    store.put(ada, "k", "newest")
    assert store.get(ada, "k") == "newest", "nobody has it yet: the leader answers"
    assert leader.reads == 1


def test_monotonic_reads_never_go_back_in_time():
    store, (_, b, c) = one_partition("a b c")
    writer, reader = Session(), Session()
    store.put(writer, "comment", "first")
    store.replicate(10)
    store.put(writer, "comment", "edited")
    b.crash()
    store.replicate(10)  # b at 1, c at 2
    b.restart()
    c.crash()
    assert store.get(reader, "comment") == "first", "b is the only follower up"
    c.restart()
    assert store.get(reader, "comment") == "first"
    b.crash()
    assert store.get(reader, "comment") == "edited", "c is ahead: the reader moves forward"
    b.restart()
    b_reads = b.reads
    assert store.get(reader, "comment") == "edited", "b is behind what the reader saw"
    assert b.reads == b_reads, "the reader must not be sent back to b"
    assert reader.token(0) == Token(1, 2)


def test_followers_keep_serving_reads_while_the_leader_is_down():
    store, (a, _) = one_partition("a b")
    old, fresh = Session(), Session()
    store.put(old, "k", "1")
    store.replicate(10)
    store.put(fresh, "k", "2")
    a.crash()
    assert store.get(old, "k") == "1", "b has everything this session saw"
    assert store.get(Session(), "k") == "1"
    with pytest.raises(LeaderUnavailableError):
        store.get(fresh, "k")  # only the leader had write 2
    with pytest.raises(LeaderUnavailableError):
        store.put(old, "k", "3")
    assert store.replicate(10) == 0, "a partition without a leader replicates nothing"


def test_failover_needs_a_dead_leader_and_a_live_follower():
    store, group = one_partition("a b c")
    with pytest.raises(RuntimeError, match="^(?!todo)"):
        store.failover(0)  # the leader is up
    with pytest.raises(ValueError):
        store.failover(1)
    for node in group:
        node.crash()
    with pytest.raises(LeaderUnavailableError):
        store.failover(0)
    assert (store.leader_of(0), store.epoch_of(0)) == ("a", 1), "a failed failover changes nothing"


def test_failover_takes_the_most_advanced_follower_ties_by_list_order():
    store, (a, b, _, _) = one_partition("a b c d")
    session = Session()
    store.put(session, "k", "1")
    store.put(session, "k", "2")
    store.replicate(10)
    a.crash()
    assert store.failover(0) == Failover(0, "a", "b", 2, 0), "b, c and d tie at 2: b comes first"
    assert store.get(session, "k") == "2"
    assert store.put(session, "k", "3") == 3, "the new leader continues the log"
    assert session.token(0) == Token(2, 3)
    assert b.entries_after(2, 1)[0].epoch == 2, "new writes carry the new epoch"
    assert store.replicate(10) == 2, "c and d follow b; a is down"


def test_a_session_whose_writes_survived_keeps_its_guarantees():
    store, (a, _, _) = one_partition("a b c")
    kept, lost = Session(), Session()
    store.put(kept, "k", "kept")
    store.replicate(10)
    store.put(lost, "k", "lost")
    a.crash()
    assert store.failover(0).lost_writes == 1, "one acknowledged write nobody else had"
    assert store.get(kept, "k") == "kept"
    assert store.put(kept, "k", "after") == 2
    assert store.get(kept, "k") == "after"
    for _ in range(2):  # every call fails: the client must start a new session
        with pytest.raises(LostWriteError):
            store.get(lost, "k")
        with pytest.raises(LostWriteError):
            store.put(lost, "k", "again")


def test_partitions_fail_over_independently():
    partitions = [nodes("a1 a2"), nodes("b1 b2")]
    store = ReplicatedStore(partitions)
    session = Session()
    in_a, in_b = key_in(store, 0), key_in(store, 1)
    store.put(session, in_a, "a")
    store.put(session, in_b, "b")  # neither is replicated
    partitions[0][0].crash()
    store.failover(0)
    with pytest.raises(LostWriteError):
        store.get(session, in_a)
    assert store.get(session, in_b) == "b", "partition 1 did not fail over"
    assert (store.epoch_of(0), store.epoch_of(1)) == (2, 1)


def test_an_old_leader_comes_back_without_its_lost_writes():
    store, (a, _) = one_partition("a b")
    session = Session()
    store.put(session, "k", "1")
    store.replicate(10)
    store.put(session, "k", "lost-2")
    store.put(session, "k", "lost-3")
    store.put(session, "other", "lost-4")
    a.crash()
    assert store.failover(0).lost_writes == 3
    a.restart()

    fresh = Session()
    assert store.get(fresh, "k") == "1"
    assert a.reads == 0, "a still holds lost writes: it must not answer"
    store.put(fresh, "k", "2")
    assert store.replicate(10) == 1, "a is cut back to position 1 and then gets the new write"
    assert store.truncated_entries() == 3
    assert (a.position, a.get("k")) == (2, "2")
    assert a.get("other") is None, "the lost key is gone too"
    assert store.lag("a") == 0


def test_only_writes_that_every_later_leader_had_survive_a_chain_of_failovers():
    store, (a, b, c, d) = one_partition("a b c d")
    sessions = [Session() for _ in range(6)]
    for i, session in enumerate(sessions[:5], start=1):
        store.put(session, "k", f"v{i}")
    store.replicate(3)  # b, c, d at 3
    c.crash()
    d.crash()
    store.replicate(10)  # b at 5
    a.crash()
    assert store.failover(0) == Failover(0, "a", "b", 2, 0)
    assert store.put(sessions[5], "k", "v6") == 6
    b.crash()
    c.restart()
    assert store.failover(0) == Failover(0, "b", "c", 3, 3), "c only had 3 of b's 6 entries"

    assert store.get(sessions[2], "k") == "v3", "write 3 is in every later leader's log"
    for lost in (sessions[3], sessions[5]):  # write 4 survived epoch 2 but not epoch 3
        with pytest.raises(LostWriteError):
            store.get(lost, "k")
    for node in (a, b, d):
        node.restart()
    assert store.put(Session(), "k", "v7") == 4
    store.replicate(10)
    assert store.truncated_entries() == 2 + 3, "a drops 4 and 5, b drops 4 to 6, d nothing"
    assert [(node.position, node.get("k")) for node in (a, b, d)] == [(4, "v7")] * 3


def test_two_stores_share_nothing():
    first, (a, _) = one_partition("a b")
    second, _ = one_partition("a b")
    first.put(Session(), "k", "1")
    a.crash()
    first.failover(0)
    a.restart()
    first.replicate(10)
    assert (first.leader_of(0), first.epoch_of(0), first.truncated_entries()) == ("b", 2, 1)
    assert (second.leader_of(0), second.epoch_of(0), second.truncated_entries()) == ("a", 1, 0)
