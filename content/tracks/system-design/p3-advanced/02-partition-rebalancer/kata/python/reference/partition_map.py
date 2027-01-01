from bisect import insort

from hashing import hash64
from move import Move


class PartitionMap:
    """Fixed partitions assigned to nodes, rebalanced with as few moves as possible."""

    def __init__(self, partitions: int) -> None:
        if partitions < 1:
            raise ValueError("at least one partition")
        self._partitions = partitions
        self._owner: list[str] = []
        self._owned: dict[str, list[int]] = {}  # ascending partitions of each node

    def partition_for(self, key: str) -> int:
        """The partition of a key: it never changes."""
        return hash64(key) % self._partitions

    def add_node(self, node: str) -> list[Move]:
        """Adds a node and returns the partitions moved to it."""
        if node in self._owned:
            raise ValueError(f"{node} is already in the cluster")
        if not self._owned:
            self._owner = [node] * self._partitions
            self._owned[node] = list(range(self._partitions))
            return []
        moves = []
        for _ in range(self._partitions // (len(self._owned) + 1)):
            donor = min(self._owned, key=lambda name: (-len(self._owned[name]), name))
            moves.append(Move(self._owned[donor].pop(), donor, node))
        self._owned[node] = []
        self._give(moves)
        return moves

    def remove_node(self, node: str) -> list[Move]:
        """Removes a node and returns where its partitions went."""
        if node not in self._owned:
            raise ValueError(f"{node} is not in the cluster")
        if len(self._owned) == 1:
            raise RuntimeError("cannot remove the last node")
        moves = []
        for partition in self._owned.pop(node):  # ascending
            receiver = min(self._owned, key=lambda name: (len(self._owned[name]), name))
            move = Move(partition, node, receiver)
            self._give([move])
            moves.append(move)
        return moves

    def owner_of(self, partition: int) -> str:
        if not 0 <= partition < self._partitions:
            raise ValueError(f"no partition {partition}")
        if not self._owned:
            raise RuntimeError("the cluster has no nodes")
        return self._owner[partition]

    def node_for(self, key: str) -> str:
        return self.owner_of(self.partition_for(key))

    def assignment(self) -> dict[str, list[int]]:
        """Every node, sorted, with its partitions in ascending order."""
        return {node: list(self._owned[node]) for node in sorted(self._owned)}

    def _give(self, moves: list[Move]) -> None:
        for partition, _, target in moves:
            insort(self._owned[target], partition)
            self._owner[partition] = target
