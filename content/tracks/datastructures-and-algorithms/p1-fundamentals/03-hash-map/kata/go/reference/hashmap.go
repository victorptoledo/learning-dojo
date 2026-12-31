package hashmap

const initialBuckets = 16

type entry[K comparable, V any] struct {
	key   K
	value V
	next  *entry[K, V]
}

// Map is a hash map with separate chaining, power-of-two buckets and a load factor of 0.75.
type Map[K comparable, V any] struct {
	hash    func(K) uint64
	buckets []*entry[K, V]
	length  int
}

// New returns an empty map that places its keys with the hash function.
func New[K comparable, V any](hash func(K) uint64) *Map[K, V] {
	return &Map[K, V]{hash: hash, buckets: make([]*entry[K, V], initialBuckets)}
}

// Len is the number of keys.
func (m *Map[K, V]) Len() int {
	return m.length
}

// BucketCount is the number of buckets, always a power of two.
func (m *Map[K, V]) BucketCount() int {
	return len(m.buckets)
}

// Has tells whether the key is present.
func (m *Map[K, V]) Has(key K) bool {
	return *m.find(key) != nil
}

// Get returns the value of the key, if it is present.
func (m *Map[K, V]) Get(key K) (value V, found bool) {
	if e := *m.find(key); e != nil {
		return e.value, true
	}
	return value, false
}

// Put adds or replaces, and returns the previous value if there was one.
func (m *Map[K, V]) Put(key K, value V) (previous V, replaced bool) {
	if e := *m.find(key); e != nil {
		previous, e.value = e.value, value
		return previous, true
	}
	head := m.bucket(key)
	*head = &entry[K, V]{key, value, *head}
	m.length++
	if m.length > len(m.buckets)*3/4 {
		m.grow()
	}
	return previous, false
}

// Delete removes the key and returns the value it had, if it was present.
func (m *Map[K, V]) Delete(key K) (removed V, found bool) {
	link := m.find(key)
	if *link == nil {
		return removed, false
	}
	removed = (*link).value
	*link = (*link).next
	m.length--
	return removed, true
}

// LongestChain is the number of entries in the longest bucket.
func (m *Map[K, V]) LongestChain() int {
	longest := 0
	for _, e := range m.buckets {
		length := 0
		for ; e != nil; e = e.next {
			length++
		}
		longest = max(longest, length)
	}
	return longest
}

// Keys returns all keys, in any order.
func (m *Map[K, V]) Keys() []K {
	keys := make([]K, 0, m.length)
	for _, e := range m.buckets {
		for ; e != nil; e = e.next {
			keys = append(keys, e.key)
		}
	}
	return keys
}

func (m *Map[K, V]) bucket(key K) **entry[K, V] {
	h := m.hash(key)
	return &m.buckets[(h^h>>16)&uint64(len(m.buckets)-1)]
}

// find returns the link that points to the key's entry, or the nil link at the end of its chain.
func (m *Map[K, V]) find(key K) **entry[K, V] {
	link := m.bucket(key)
	for *link != nil && (*link).key != key {
		link = &(*link).next
	}
	return link
}

func (m *Map[K, V]) grow() {
	old := m.buckets
	m.buckets = make([]*entry[K, V], 2*len(old))
	for _, e := range old {
		for e != nil {
			next := e.next
			head := m.bucket(e.key)
			e.next, *head = *head, e
			e = next
		}
	}
}
