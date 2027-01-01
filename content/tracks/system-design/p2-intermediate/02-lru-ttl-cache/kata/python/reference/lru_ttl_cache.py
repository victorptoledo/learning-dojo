import threading
from collections import OrderedDict
from collections.abc import Callable
from datetime import datetime, timedelta

from cache_stats import CacheStats


class LruTtlCache[K, V]:
    """A bounded, thread-safe cache with LRU eviction and a time to live per entry."""

    def __init__(self, capacity: int, default_ttl: timedelta, now: Callable[[], datetime]) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        _require_positive(default_ttl)
        self._capacity = capacity
        self._default_ttl = default_ttl
        self._now = now
        self._entries: OrderedDict[K, tuple[V, datetime]] = OrderedDict()  # least recent first
        self._hits = self._misses = self._evictions = self._expirations = 0
        self._lock = threading.RLock()

    def put(self, key: K, value: V, ttl: timedelta | None = None) -> None:
        """Stores the value; without a TTL of its own, the default one applies."""
        ttl = self._default_ttl if ttl is None else ttl
        _require_positive(ttl)
        with self._lock:
            now = self._now()
            if key not in self._entries and len(self._entries) >= self._capacity:
                self._make_room(now)
            self._entries[key] = (value, now + ttl)
            self._entries.move_to_end(key)

    def get(self, key: K) -> V | None:
        with self._lock:
            entry = self._lookup(key)
            if entry is None:
                self._misses += 1
                return None
            self._hits += 1
            return entry[0]

    def get_or_load(self, key: K, loader: Callable[[K], V]) -> V:
        """The cached value, or the loader's result (loaded once, then cached)."""
        with self._lock:  # held while loading: concurrent callers wait, then hit
            entry = self._lookup(key)
            if entry is not None:
                self._hits += 1
                return entry[0]
            self._misses += 1
            value = loader(key)
            self.put(key, value)
            return value

    def invalidate(self, key: K) -> bool:
        """Removes the key; True if a live entry was there."""
        with self._lock:
            entry = self._entries.pop(key, None)
            return entry is not None and self._now() < entry[1]

    def size(self) -> int:
        """Live entries (expired ones are removed first)."""
        with self._lock:
            self._remove_expired(self._now())
            return len(self._entries)

    def stats(self) -> CacheStats:
        with self._lock:
            return CacheStats(self._hits, self._misses, self._evictions, self._expirations)

    def _lookup(self, key: K) -> tuple[V, datetime] | None:
        entry = self._entries.get(key)
        if entry is not None and self._now() >= entry[1]:
            del self._entries[key]
            self._expirations += 1
            return None
        if entry is not None:
            self._entries.move_to_end(key)
        return entry

    def _make_room(self, now: datetime) -> None:
        self._remove_expired(now)
        if len(self._entries) >= self._capacity:
            self._entries.popitem(last=False)
            self._evictions += 1

    def _remove_expired(self, now: datetime) -> None:
        expired = [key for key, (_, expires_at) in self._entries.items() if now >= expires_at]
        for key in expired:
            del self._entries[key]
        self._expirations += len(expired)


def _require_positive(ttl: timedelta) -> None:
    if ttl <= timedelta(0):
        raise ValueError("a TTL must be positive")
