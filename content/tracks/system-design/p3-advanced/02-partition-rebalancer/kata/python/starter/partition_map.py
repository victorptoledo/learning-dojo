from move import Move


class PartitionMap:
    """Fixed partitions assigned to nodes, rebalanced with as few moves as possible."""

    def __init__(self, partitions: int) -> None:
        raise NotImplementedError("todo partition map")

    def partition_for(self, key: str) -> int:
        """The partition of a key: it never changes."""
        raise NotImplementedError("todo partition for a key")

    def add_node(self, node: str) -> list[Move]:
        """Adds a node and returns the partitions moved to it."""
        raise NotImplementedError("todo add node")

    def remove_node(self, node: str) -> list[Move]:
        """Removes a node and returns where its partitions went."""
        raise NotImplementedError("todo remove node")

    def owner_of(self, partition: int) -> str:
        raise NotImplementedError("todo owner of a partition")

    def node_for(self, key: str) -> str:
        raise NotImplementedError("todo node for a key")

    def assignment(self) -> dict[str, list[int]]:
        """Every node, sorted, with its partitions in ascending order."""
        raise NotImplementedError("todo assignment")
