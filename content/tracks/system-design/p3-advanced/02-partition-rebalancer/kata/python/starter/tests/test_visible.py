from move import Move
from partition_map import PartitionMap


def test_the_first_node_owns_every_partition():
    cluster = PartitionMap(4)
    assert cluster.add_node("n1") == []
    assert cluster.owner_of(3) == "n1"


def test_a_second_node_takes_half_the_partitions():
    cluster = PartitionMap(4)
    cluster.add_node("n1")
    assert cluster.add_node("n2") == [Move(3, "n1", "n2"), Move(2, "n1", "n2")]
