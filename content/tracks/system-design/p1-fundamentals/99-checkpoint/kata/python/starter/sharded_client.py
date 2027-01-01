from collections.abc import Mapping

from shard import Shard


class ShardedClient:
    """Places keys on a ring of shards with replicas, health tracking and a filter per shard."""

    def __init__(
        self, shards: Mapping[str, Shard], virtual_nodes: int, replicas: int, failure_threshold: int
    ) -> None:
        raise NotImplementedError("todo client")

    def put(self, key: str, value: str) -> int:
        """Writes to the healthy replicas; returns how many acknowledged."""
        raise NotImplementedError("todo put")

    def get(self, key: str) -> str | None:
        """The first value found on a healthy replica that may hold the key."""
        raise NotImplementedError("todo get")

    def healthy(self) -> list[str]:
        """The names of the healthy shards, sorted."""
        raise NotImplementedError("todo healthy")

    def probe(self) -> None:
        """Pings the shards that are down and brings back those that answer."""
        raise NotImplementedError("todo probe")

    def skipped_by_filter(self) -> int:
        """Reads not sent to a shard because its Bloom filter ruled the key out."""
        raise NotImplementedError("todo skipped")
