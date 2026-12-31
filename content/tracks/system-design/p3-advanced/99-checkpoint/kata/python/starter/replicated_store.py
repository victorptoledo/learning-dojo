from collections.abc import Sequence

from failover import Failover
from node import Node
from session import Session


class ReplicatedStore:
    """A partitioned key-value store with asynchronous followers and session guarantees."""

    def __init__(self, partitions: Sequence[Sequence[Node]]) -> None:
        raise NotImplementedError("todo store")

    def partition_for(self, key: str) -> int:
        raise NotImplementedError("todo partition for a key")

    def leader_of(self, partition: int) -> str:
        raise NotImplementedError("todo leader of a partition")

    def epoch_of(self, partition: int) -> int:
        raise NotImplementedError("todo epoch of a partition")

    def put(self, session: Session, key: str, value: str) -> int:
        """Appends on the leader and returns the position."""
        raise NotImplementedError("todo put")

    def get(self, session: Session, key: str) -> str | None:
        """Reads from the first follower that keeps the session's guarantees, or the leader."""
        raise NotImplementedError("todo get")

    def replicate(self, max_entries: int) -> int:
        """Ships up to `max_entries` to each follower; returns how many in total."""
        raise NotImplementedError("todo replicate")

    def lag(self, node: str) -> int:
        """How far a node is behind its leader."""
        raise NotImplementedError("todo lag")

    def failover(self, partition: int) -> Failover:
        """Promotes the most advanced follower of a partition whose leader is down."""
        raise NotImplementedError("todo failover")

    def truncated_entries(self) -> int:
        """How many lost entries `replicate` has dropped from the nodes."""
        raise NotImplementedError("todo truncated entries")
