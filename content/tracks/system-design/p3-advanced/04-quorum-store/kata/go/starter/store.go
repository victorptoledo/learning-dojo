package quorum

// Store is the coordinator of a leaderless store with N replicas, write quorum W and read
// quorum R.
type Store struct{}

// NewStore returns a coordinator over these replicas.
func NewStore(replicas []*Replica, w, r int) (*Store, error) {
	panic("todo store")
}

// Overlapping is true when every read quorum overlaps every write quorum (W + R > N).
func (s *Store) Overlapping() bool {
	panic("todo overlapping")
}

// Put writes to every reachable replica; it fails with fewer than W acknowledgements.
func (s *Store) Put(key, value string) (version int, err error) {
	panic("todo put")
}

// Get reads R replicas, returns the newest value and repairs the stale ones.
func (s *Store) Get(key string) (value string, found bool, err error) {
	panic("todo get")
}

// ReadRepairs counts the repair writes sent by reads so far.
func (s *Store) ReadRepairs() int {
	panic("todo read repairs")
}
