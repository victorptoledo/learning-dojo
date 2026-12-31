from typing import NamedTuple


class CacheStats(NamedTuple):
    """Counters since the cache was created."""

    hits: int
    misses: int
    evictions: int
    expirations: int
