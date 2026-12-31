import random

import pytest
from hashing import hash64
from move import Move
from partition_map import PartitionMap


def cluster_of(partitions: int, *nodes: str) -> PartitionMap:
    cluster = PartitionMap(partitions)
    for node in nodes:
        cluster.add_node(node)
    return cluster


def assert_balanced(cluster: PartitionMap, partitions: int) -> None:
    assignment = cluster.assignment()
    owned = sorted(p for parts in assignment.values() for p in parts)
    assert owned == list(range(partitions)), "every partition needs exactly one owner"
    for node, parts in assignment.items():
        assert parts == sorted(parts)
        assert {cluster.owner_of(p) for p in parts} <= {node}
    sizes = [len(parts) for parts in assignment.values()]
    assert max(sizes) - min(sizes) <= 1, f"unbalanced: {assignment}"


def test_the_worked_example_of_the_statement():
    cluster = PartitionMap(6)
    assert cluster.add_node("n1") == []
    assert cluster.add_node("n2") == [Move(p, "n1", "n2") for p in (5, 4, 3)]
    assert cluster.add_node("n3") == [Move(2, "n1", "n3"), Move(5, "n2", "n3")]
    assert cluster.assignment() == {"n1": [0, 1], "n2": [3, 4], "n3": [2, 5]}
    assert cluster.remove_node("n2") == [Move(3, "n2", "n1"), Move(4, "n2", "n3")]
    assert list(cluster.assignment()) == ["n1", "n3"]


def test_adding_a_node_moves_partitions_only_to_it_and_as_few_as_needed():
    cluster = PartitionMap(256)
    for n in range(1, 10):
        moves = cluster.add_node(f"node-{n}")
        assert len(moves) == (0 if n == 1 else 256 // n)
        assert all(move.target == f"node-{n}" != move.source for move in moves)
        assert_balanced(cluster, 256)


def test_removing_a_node_moves_only_its_partitions():
    cluster = cluster_of(64, "n1", "n2", "n3", "n4", "n5")
    before = cluster.assignment()
    moves = cluster.remove_node("n3")
    assert [move.partition for move in moves] == before.pop("n3")
    assert {move.source for move in moves} == {"n3"}
    after = cluster.assignment()
    for node, parts in before.items():
        assert set(parts) <= set(after[node]), f"{node} lost a partition"
    assert_balanced(cluster, 64)


def test_keys_keep_their_partition_and_move_only_with_it():
    cluster = cluster_of(32, "a", "b")
    keys = [f"user-{i}" for i in range(2000)]
    before = {key: cluster.node_for(key) for key in keys}
    moved = {move.partition for move in cluster.add_node("c")}
    for key in keys:
        assert cluster.partition_for(key) == hash64(key) % 32
        assert (cluster.node_for(key) != before[key]) == (hash64(key) % 32 in moved), key


def test_any_sequence_of_joins_and_leaves_stays_balanced():
    chance = random.Random(7)
    cluster = PartitionMap(100)
    nodes: list[str] = []
    for step in range(200):
        if len(nodes) < 2 or (len(nodes) < 12 and chance.random() < 0.5):
            nodes.append(f"n{step}")
            cluster.add_node(nodes[-1])
        else:
            cluster.remove_node(nodes.pop(chance.randrange(len(nodes))))
        assert_balanced(cluster, 100)


def test_more_nodes_than_partitions_leave_some_nodes_empty():
    cluster = cluster_of(2, "a", "b")
    assert cluster.add_node("c") == []
    assert cluster.assignment()["c"] == []
    assert_balanced(cluster, 2)
    assert cluster.remove_node("c") == []


def test_changing_the_answer_of_assignment_changes_nothing():
    cluster = cluster_of(4, "a", "b")
    cluster.assignment()["a"].clear()
    assert cluster.assignment() == {"a": [0, 1], "b": [2, 3]}


def test_invalid_operations_are_refused():
    with pytest.raises(ValueError):
        PartitionMap(0)
    cluster = PartitionMap(8)
    with pytest.raises(RuntimeError):
        cluster.owner_of(0)
    cluster.add_node("a")
    with pytest.raises(ValueError):
        cluster.add_node("a")
    with pytest.raises(ValueError):
        cluster.remove_node("ghost")
    for partition in (8, -1):
        with pytest.raises(ValueError):
            cluster.owner_of(partition)
    with pytest.raises(RuntimeError):
        cluster.remove_node("a")
