package lru

// Stats are counters since the cache was created.
type Stats struct{ Hits, Misses, Evictions, Expirations int }
