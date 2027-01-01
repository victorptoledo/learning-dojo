package hashmap

// Map is a hash map with separate chaining, power-of-two buckets and a load factor of 0.75.
type Map[K comparable, V any] struct{}

// New returns an empty map that places its keys with the hash function.
func New[K comparable, V any](hash func(K) uint64) *Map[K, V] {
	panic("todo new")
}

// Len is the number of keys.
func (m *Map[K, V]) Len() int {
	panic("todo len")
}

// BucketCount is the number of buckets, always a power of two.
func (m *Map[K, V]) BucketCount() int {
	panic("todo bucket count")
}

// Has tells whether the key is present.
func (m *Map[K, V]) Has(key K) bool {
	panic("todo has")
}

// Get returns the value of the key, if it is present.
func (m *Map[K, V]) Get(key K) (value V, found bool) {
	panic("todo get")
}

// Put adds or replaces, and returns the previous value if there was one.
func (m *Map[K, V]) Put(key K, value V) (previous V, replaced bool) {
	panic("todo put")
}

// Delete removes the key and returns the value it had, if it was present.
func (m *Map[K, V]) Delete(key K) (removed V, found bool) {
	panic("todo delete")
}

// LongestChain is the number of entries in the longest bucket.
func (m *Map[K, V]) LongestChain() int {
	panic("todo longest chain")
}

// Keys returns all keys, in any order.
func (m *Map[K, V]) Keys() []K {
	panic("todo keys")
}
