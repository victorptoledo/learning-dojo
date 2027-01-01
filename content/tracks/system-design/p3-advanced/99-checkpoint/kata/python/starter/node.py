from typing import NamedTuple

from errors import NodeDownError


class LogEntry(NamedTuple):
    """One write in a partition's replication log: positions are 1, 2, 3, ..."""

    epoch: int
    position: int
    key: str
    value: str


class Node:
    """A copy of one partition: its replication log and the data the log produces.

    The leader appends; followers apply the leader's entries in order.
    """

    def __init__(self, name: str) -> None:
        self.name = name
        self.is_down = False
        self.reads = 0
        self._log: list[LogEntry] = []
        self._data: dict[str, str] = {}

    @property
    def position(self) -> int:
        """Position of the last entry in this node's log (0 when empty)."""
        return len(self._log)

    @property
    def last_epoch(self) -> int:
        """Epoch of the last entry in this node's log (0 when empty)."""
        return self._log[-1].epoch if self._log else 0

    def append(self, epoch: int, key: str, value: str) -> LogEntry:
        """As a leader: writes the next entry of the log, in the given epoch."""
        entry = LogEntry(epoch, self.position + 1, key, value)
        self.apply(entry)
        return entry

    def apply(self, entry: LogEntry) -> None:
        """As a follower: applies the leader's entry right after this node's position."""
        self._check_up()
        if entry.position != self.position + 1:
            raise RuntimeError(f"{self.name} is at {self.position}, cannot apply {entry.position}")
        self._log.append(entry)
        self._data[entry.key] = entry.value

    def entries_after(self, position: int, limit: int) -> list[LogEntry]:
        """Up to `limit` entries after a position, in order."""
        self._check_up()
        return self._log[position : position + limit]

    def get(self, key: str) -> str | None:
        self._check_up()
        self.reads += 1
        return self._data.get(key)

    def truncate_to(self, position: int) -> int:
        """Drops every entry after `position` and rebuilds the data; returns how many went."""
        self._check_up()
        dropped = len(self._log[position:])
        del self._log[position:]
        self._data = {entry.key: entry.value for entry in self._log}
        return dropped

    def crash(self) -> None:
        self.is_down = True

    def restart(self) -> None:
        self.is_down = False

    def _check_up(self) -> None:
        if self.is_down:
            raise NodeDownError(f"{self.name} is down")
