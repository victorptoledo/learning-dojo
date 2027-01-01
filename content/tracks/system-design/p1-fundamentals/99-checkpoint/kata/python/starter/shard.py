from typing import Protocol


class ShardUnavailableError(Exception):
    """Raised by a shard that cannot serve (a timeout, a refused connection)."""


class UnavailableError(Exception):
    """Raised by the client when no replica of a key accepted a write."""


class Shard(Protocol):
    """One cache server. Every method may raise ShardUnavailableError."""

    def put(self, key: str, value: str) -> None: ...

    def get(self, key: str) -> str | None: ...

    def ping(self) -> bool:
        """The health check: True when the shard can serve again."""
        ...
