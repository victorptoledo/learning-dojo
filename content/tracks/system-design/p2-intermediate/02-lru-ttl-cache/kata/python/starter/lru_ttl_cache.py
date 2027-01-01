from collections.abc import Callable
from datetime import datetime, timedelta

from cache_stats import CacheStats


class LruTtlCache[K, V]:
    """A bounded, thread-safe cache with LRU eviction and a time to live per entry."""

    def __init__(self, capacity: int, default_ttl: timedelta, now: Callable[[], datetime]) -> None:
        raise NotImplementedError("todo cache")

    def put(self, key: K, value: V, ttl: timedelta | None = None) -> None:
        """Stores the value; without a TTL of its own, the default one applies."""
        raise NotImplementedError("todo put")

    def get(self, key: K) -> V | None:
        raise NotImplementedError("todo get")

    def get_or_load(self, key: K, loader: Callable[[K], V]) -> V:
        """The cached value, or the loader's result (loaded once, then cached)."""
        raise NotImplementedError("todo get or load")

    def invalidate(self, key: K) -> bool:
        """Removes the key; True if a live entry was there."""
        raise NotImplementedError("todo invalidate")

    def size(self) -> int:
        """Live entries (expired ones are removed first)."""
        raise NotImplementedError("todo size")

    def stats(self) -> CacheStats:
        raise NotImplementedError("todo stats")
