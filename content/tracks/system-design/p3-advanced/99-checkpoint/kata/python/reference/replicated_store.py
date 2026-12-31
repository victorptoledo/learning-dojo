import sys
from collections.abc import Iterator, Sequence

from errors import LeaderUnavailableError, LostWriteError
from failover import Failover
from hashing import hash64
from node import Node
from session import Session, Token


class _Group:
    """The nodes of one partition and the history of its epochs."""

    def __init__(self, nodes: Sequence[Node]) -> None:
        self.nodes = tuple(nodes)
        self.leader = nodes[0]
        self.starts = [0]  # the position where epoch e began is at index e - 1

    @property
    def epoch(self) -> int:
        return len(self.starts)

    def survived(self, epoch: int) -> int:
        """The highest position of an epoch that is still part of the history."""
        return min(self.starts[epoch:], default=sys.maxsize)

    def usable(self, node: Node) -> bool:
        return node.position <= self.survived(node.last_epoch)

    def followers(self) -> Iterator[Node]:
        """The followers that are up, in list order."""
        return (node for node in self.nodes if node is not self.leader and not node.is_down)


class ReplicatedStore:
    """A partitioned key-value store with asynchronous followers and session guarantees."""

    def __init__(self, partitions: Sequence[Sequence[Node]]) -> None:
        names = [node.name for nodes in partitions for node in nodes]
        if not partitions or not all(partitions):
            raise ValueError("at least one partition, and one node in each")
        if len(set(names)) != len(names):
            raise ValueError("a node serves one partition only")
        self._groups = [_Group(nodes) for nodes in partitions]
        self._truncated = 0

    def partition_for(self, key: str) -> int:
        return hash64(key) % len(self._groups)

    def leader_of(self, partition: int) -> str:
        return self._group(partition).leader.name

    def epoch_of(self, partition: int) -> int:
        return self._group(partition).epoch

    def put(self, session: Session, key: str, value: str) -> int:
        """Appends on the leader and returns the position."""
        partition = self.partition_for(key)
        group = self._groups[partition]
        self._seen(session, partition)
        if group.leader.is_down:
            raise LeaderUnavailableError(f"the leader of partition {partition} is down")
        entry = group.leader.append(group.epoch, key, value)
        session.advance(partition, Token(entry.epoch, entry.position))
        return entry.position

    def get(self, session: Session, key: str) -> str | None:
        """Reads from the first follower that keeps the session's guarantees, or the leader."""
        partition = self.partition_for(key)
        group = self._groups[partition]
        seen = self._seen(session, partition)
        ready = (n for n in group.followers() if group.usable(n) and n.position >= seen)
        node = next(ready, group.leader)
        if node.is_down:
            raise LeaderUnavailableError(f"no node of partition {partition} can answer")
        value = node.get(key)
        session.advance(partition, Token(group.epoch, max(seen, node.position)))
        return value

    def replicate(self, max_entries: int) -> int:
        """Ships up to `max_entries` to each follower; returns how many in total."""
        if max_entries < 1:
            raise ValueError("max_entries must be at least 1")
        shipped = 0
        for group in self._groups:
            if group.leader.is_down:
                continue
            for node in group.followers():
                if not group.usable(node):
                    self._truncated += node.truncate_to(group.survived(node.last_epoch))
                for entry in group.leader.entries_after(node.position, max_entries):
                    node.apply(entry)
                    shipped += 1
        return shipped

    def lag(self, node: str) -> int:
        """How far a node is behind its leader."""
        for group in self._groups:
            for candidate in group.nodes:
                if candidate.name == node:
                    return max(0, group.leader.position - candidate.position)
        raise ValueError(f"unknown node: {node}")

    def failover(self, partition: int) -> Failover:
        """Promotes the most advanced follower of a partition whose leader is down."""
        group = self._group(partition)
        old = group.leader
        if not old.is_down:
            raise RuntimeError(f"the leader of partition {partition} is up")
        candidates = [node for node in group.followers() if group.usable(node)]
        if not candidates:
            raise LeaderUnavailableError(f"partition {partition} has no follower to promote")
        new = max(candidates, key=lambda node: node.position)  # the first one on ties
        group.starts.append(new.position)
        group.leader = new
        lost = max(0, old.position - new.position)
        return Failover(partition, old.name, new.name, group.epoch, lost)

    def truncated_entries(self) -> int:
        """How many lost entries `replicate` has dropped from the nodes."""
        return self._truncated

    def _group(self, partition: int) -> _Group:
        if not 0 <= partition < len(self._groups):
            raise ValueError(f"no partition {partition}")
        return self._groups[partition]

    def _seen(self, session: Session, partition: int) -> int:
        """The position the session has seen in this partition."""
        token = session.token(partition)
        if token is None:
            return 0
        if token.position > self._groups[partition].survived(token.epoch):
            raise LostWriteError(f"a failover of partition {partition} lost a write you saw")
        return token.position
