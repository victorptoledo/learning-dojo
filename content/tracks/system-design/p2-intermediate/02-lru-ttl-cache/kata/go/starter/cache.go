package lru

import (
	"time"
)

// Cache is bounded, evicts the least recently used entry, gives every entry a time to live
// and is safe for concurrent use.
type Cache[K comparable, V any] struct{}

// New returns an empty cache.
func New[K comparable, V any](capacity int, defaultTTL time.Duration, now func() time.Time) (*Cache[K, V], error) {
	panic("todo cache")
}

// Put stores the value with the default TTL.
func (c *Cache[K, V]) Put(key K, value V) {
	panic("todo put")
}

// PutTTL stores the value with its own TTL.
func (c *Cache[K, V]) PutTTL(key K, value V, ttl time.Duration) error {
	panic("todo put with a TTL")
}

// Get returns the live value of the key and whether there was one.
func (c *Cache[K, V]) Get(key K) (V, bool) {
	panic("todo get")
}

// GetOrLoad returns the cached value, or the loader's result (loaded once, then cached).
func (c *Cache[K, V]) GetOrLoad(key K, loader func(K) (V, error)) (V, error) {
	panic("todo get or load")
}

// Invalidate removes the key and tells whether a live entry was there.
func (c *Cache[K, V]) Invalidate(key K) bool {
	panic("todo invalidate")
}

// Len counts the live entries (expired ones are removed first).
func (c *Cache[K, V]) Len() int {
	panic("todo len")
}

// Stats returns the counters so far.
func (c *Cache[K, V]) Stats() Stats {
	panic("todo stats")
}
