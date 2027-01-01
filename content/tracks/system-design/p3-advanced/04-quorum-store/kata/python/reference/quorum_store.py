from collections.abc import Sequence

from replica import QuorumNotReachedError, Replica, ReplicaDownError, Versioned


class QuorumStore:
    """The coordinator of a leaderless store with N replicas and quorums W and R."""

    def __init__(self, replicas: Sequence[Replica], w: int, r: int) -> None:
        if not (1 <= w <= len(replicas) and 1 <= r <= len(replicas)):
            raise ValueError("need N >= 1 and 1 <= W, R <= N")
        self._replicas = tuple(replicas)
        self._w = w
        self._r = r
        self._last_version = 0
        self._repairs = 0

    def overlapping(self) -> bool:
        """True when every read quorum overlaps every write quorum (W + R > N)."""
        return self._w + self._r > len(self._replicas)

    def put(self, key: str, value: str) -> int:
        """Writes to every reachable replica; fails with fewer than W acknowledgements."""
        self._last_version += 1
        versioned = Versioned(value, self._last_version)
        acks = sum(self._write(replica, key, versioned) for replica in self._replicas)
        if acks < self._w:
            raise QuorumNotReachedError(f"write of {key}: {acks} of {self._w} acknowledgements")
        return versioned.version

    def get(self, key: str) -> str | None:
        """Reads R replicas, returns the newest value and repairs the stale ones."""
        answers: list[tuple[Replica, Versioned | None]] = []
        for replica in self._replicas:
            if len(answers) == self._r:
                break
            try:
                answers.append((replica, replica.read(key)))
            except ReplicaDownError:
                continue  # try the next replica
        if len(answers) < self._r:
            raise QuorumNotReachedError(f"read of {key}: {len(answers)} of {self._r} answers")
        found = [versioned for _, versioned in answers if versioned is not None]
        if not found:
            return None
        newest = max(found, key=lambda versioned: versioned.version)
        for replica, versioned in answers:
            if versioned is None or versioned.version < newest.version:
                self._repairs += self._write(replica, key, newest)
        return newest.value

    def read_repairs(self) -> int:
        """Repair writes sent by reads so far."""
        return self._repairs

    @staticmethod
    def _write(replica: Replica, key: str, versioned: Versioned) -> bool:
        """False when the replica is down: it simply does not acknowledge."""
        try:
            replica.write(key, versioned)
        except ReplicaDownError:
            return False
        return True
