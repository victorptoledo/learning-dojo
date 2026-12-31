from dataclasses import dataclass


class ReplicaDownError(Exception):
    """Raised by a replica that cannot be reached."""


class QuorumNotReachedError(Exception):
    """Raised when fewer replicas than the quorum answered."""


@dataclass(frozen=True, slots=True)
class Versioned:
    """A value with the version the coordinator gave it; higher versions are newer."""

    value: str
    version: int


class Replica:
    """One in-memory replica. It keeps the highest version it was sent for each key."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.up = True
        self.reads = self.writes = 0
        self._data: dict[str, Versioned] = {}

    def write(self, key: str, versioned: Versioned) -> None:
        self._check()
        self.writes += 1
        old = self._data.get(key)
        if old is None or versioned.version > old.version:
            self._data[key] = versioned

    def read(self, key: str) -> Versioned | None:
        self._check()
        self.reads += 1
        return self._data.get(key)

    def stored(self, key: str) -> Versioned | None:
        """What the replica holds, even while down (for tests and debugging)."""
        return self._data.get(key)

    def _check(self) -> None:
        if not self.up:
            raise ReplicaDownError(f"{self.name} is down")
