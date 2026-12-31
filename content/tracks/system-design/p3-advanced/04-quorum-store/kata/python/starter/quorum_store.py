from collections.abc import Sequence

from replica import Replica


class QuorumStore:
    """The coordinator of a leaderless store with N replicas and quorums W and R."""

    def __init__(self, replicas: Sequence[Replica], w: int, r: int) -> None:
        raise NotImplementedError("todo store")

    def overlapping(self) -> bool:
        """True when every read quorum overlaps every write quorum (W + R > N)."""
        raise NotImplementedError("todo overlapping")

    def put(self, key: str, value: str) -> int:
        """Writes to every reachable replica; fails with fewer than W acknowledgements."""
        raise NotImplementedError("todo put")

    def get(self, key: str) -> str | None:
        """Reads R replicas, returns the newest value and repairs the stale ones."""
        raise NotImplementedError("todo get")

    def read_repairs(self) -> int:
        """Repair writes sent by reads so far."""
        raise NotImplementedError("todo read repairs")
