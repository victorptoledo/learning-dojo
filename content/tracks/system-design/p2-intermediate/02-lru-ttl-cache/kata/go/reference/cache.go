package lru

import (
	"container/list"
	"errors"
	"sync"
	"time"
)

// Cache is bounded, evicts the least recently used entry, gives every entry a time to live
// and is safe for concurrent use.
type Cache[K comparable, V any] struct {
	mu         sync.Mutex
	capacity   int
	defaultTTL time.Duration
	now        func() time.Time
	order      *list.List // of entry[K, V], least recently used first
	elements   map[K]*list.Element
	stats      Stats
}

type entry[K comparable, V any] struct {
	key       K
	value     V
	expiresAt time.Time
}

// New returns an empty cache.
func New[K comparable, V any](capacity int, defaultTTL time.Duration, now func() time.Time) (*Cache[K, V], error) {
	if capacity < 1 {
		return nil, errors.New("capacity must be at least 1")
	}
	if defaultTTL <= 0 {
		return nil, errTTL
	}
	return &Cache[K, V]{
		capacity:   capacity,
		defaultTTL: defaultTTL,
		now:        now,
		order:      list.New(),
		elements:   make(map[K]*list.Element, capacity),
	}, nil
}

// Put stores the value with the default TTL.
func (c *Cache[K, V]) Put(key K, value V) {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.put(key, value, c.defaultTTL)
}

// PutTTL stores the value with its own TTL.
func (c *Cache[K, V]) PutTTL(key K, value V, ttl time.Duration) error {
	if ttl <= 0 {
		return errTTL
	}
	c.mu.Lock()
	defer c.mu.Unlock()
	c.put(key, value, ttl)
	return nil
}

// Get returns the live value of the key and whether there was one.
func (c *Cache[K, V]) Get(key K) (V, bool) {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.get(key)
}

// GetOrLoad returns the cached value, or the loader's result (loaded once, then cached).
func (c *Cache[K, V]) GetOrLoad(key K, loader func(K) (V, error)) (V, error) {
	c.mu.Lock() // held while loading: concurrent callers wait, then hit
	defer c.mu.Unlock()
	if value, found := c.get(key); found {
		return value, nil
	}
	value, err := loader(key)
	if err != nil {
		var zero V
		return zero, err
	}
	c.put(key, value, c.defaultTTL)
	return value, nil
}

// Invalidate removes the key and tells whether a live entry was there.
func (c *Cache[K, V]) Invalidate(key K) bool {
	c.mu.Lock()
	defer c.mu.Unlock()
	element, found := c.elements[key]
	if !found {
		return false
	}
	return c.now().Before(c.remove(element).expiresAt)
}

// Len counts the live entries (expired ones are removed first).
func (c *Cache[K, V]) Len() int {
	c.mu.Lock()
	defer c.mu.Unlock()
	c.removeExpired(c.now())
	return len(c.elements)
}

// Stats returns the counters so far.
func (c *Cache[K, V]) Stats() Stats {
	c.mu.Lock()
	defer c.mu.Unlock()
	return c.stats
}

var errTTL = errors.New("a TTL must be positive")

// The methods below expect the lock to be held.

func (c *Cache[K, V]) get(key K) (V, bool) {
	element, found := c.elements[key]
	if found && !c.now().Before(element.Value.(entry[K, V]).expiresAt) {
		c.remove(element)
		c.stats.Expirations++
		found = false
	}
	if !found {
		c.stats.Misses++
		var zero V
		return zero, false
	}
	c.stats.Hits++
	c.order.MoveToBack(element)
	return element.Value.(entry[K, V]).value, true
}

func (c *Cache[K, V]) put(key K, value V, ttl time.Duration) {
	now := c.now()
	if element, found := c.elements[key]; found {
		c.remove(element)
	} else if len(c.elements) >= c.capacity {
		c.makeRoom(now)
	}
	c.elements[key] = c.order.PushBack(entry[K, V]{key, value, now.Add(ttl)})
}

func (c *Cache[K, V]) makeRoom(now time.Time) {
	c.removeExpired(now)
	if len(c.elements) >= c.capacity {
		c.remove(c.order.Front())
		c.stats.Evictions++
	}
}

func (c *Cache[K, V]) removeExpired(now time.Time) {
	for _, element := range c.elements {
		if !now.Before(element.Value.(entry[K, V]).expiresAt) {
			c.remove(element)
			c.stats.Expirations++
		}
	}
}

func (c *Cache[K, V]) remove(element *list.Element) entry[K, V] {
	removed := c.order.Remove(element).(entry[K, V])
	delete(c.elements, removed.key)
	return removed
}
