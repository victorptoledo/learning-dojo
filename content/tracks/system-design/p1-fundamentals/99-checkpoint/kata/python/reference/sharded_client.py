from collections.abc import Mapping
from dataclasses import dataclass, field

from bloom_filter import BloomFilter
from hash_ring import HashRing
from shard import Shard, ShardUnavailableError, UnavailableError


@dataclass(slots=True)
class ShardState:
    shard: Shard
    filter: BloomFilter = field(default_factory=lambda: BloomFilter.for_capacity(100_000, 0.01))
    failures: int = 0
    down: bool = False


class ShardedClient:
    """Places keys on a ring of shards with replicas, health tracking and a filter per shard."""

    def __init__(
        self, shards: Mapping[str, Shard], virtual_nodes: int, replicas: int, failure_threshold: int
    ) -> None:
        if not shards or replicas < 1 or failure_threshold < 1:
            raise ValueError("need shards, at least one replica and a threshold of at least 1")
        self._ring = HashRing(virtual_nodes)
        self._replicas = replicas
        self._failure_threshold = failure_threshold
        self._states = {name: ShardState(shard) for name, shard in shards.items()}
        self._skipped = 0
        for name in shards:
            self._ring.add(name)

    def put(self, key: str, value: str) -> int:
        """Writes to the healthy replicas; returns how many acknowledged."""
        acks = 0
        for state in self._healthy_replicas(key):
            try:
                state.shard.put(key, value)
            except ShardUnavailableError:
                self._failed(state)
            else:
                state.failures = 0
                state.filter.add(key)
                acks += 1
        if acks == 0:
            raise UnavailableError(f"no replica of {key} accepted the write")
        return acks

    def get(self, key: str) -> str | None:
        """The first value found on a healthy replica that may hold the key."""
        for state in self._healthy_replicas(key):
            if not state.filter.might_contain(key):
                self._skipped += 1
                continue
            try:
                value = state.shard.get(key)
            except ShardUnavailableError:
                self._failed(state)
                continue
            state.failures = 0
            if value is not None:
                return value
        return None

    def healthy(self) -> list[str]:
        """The names of the healthy shards, sorted."""
        return sorted(name for name, state in self._states.items() if not state.down)

    def probe(self) -> None:
        """Pings the shards that are down and brings back those that answer."""
        for state in self._states.values():
            if state.down and state.shard.ping():
                state.down = False
                state.failures = 0

    def skipped_by_filter(self) -> int:
        """Reads not sent to a shard because its Bloom filter ruled the key out."""
        return self._skipped

    def _healthy_replicas(self, key: str) -> list[ShardState]:
        states = [self._states[name] for name in self._ring.nodes_for(key, self._replicas)]
        return [state for state in states if not state.down]

    def _failed(self, state: ShardState) -> None:
        state.failures += 1
        if state.failures >= self._failure_threshold:
            state.down = True
