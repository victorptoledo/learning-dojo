package replicated

// Store is a partitioned key-value store with asynchronous followers and session guarantees.
type Store struct{}

// NewStore returns a store in which partition i is served by partitions[i].
func NewStore(partitions [][]*Node) (*Store, error) {
	panic("todo store")
}

// PartitionFor returns the partition of a key.
func (s *Store) PartitionFor(key string) int {
	panic("todo partition for a key")
}

// LeaderOf returns the name of the partition's leader.
func (s *Store) LeaderOf(partition int) (string, error) {
	panic("todo leader of a partition")
}

// EpochOf returns the partition's current epoch.
func (s *Store) EpochOf(partition int) (int, error) {
	panic("todo epoch of a partition")
}

// Put appends on the leader and returns the position.
func (s *Store) Put(session *Session, key, value string) (position int, err error) {
	panic("todo put")
}

// Get reads from the first follower that keeps the session's guarantees, or from the leader.
func (s *Store) Get(session *Session, key string) (value string, found bool, err error) {
	panic("todo get")
}

// Replicate ships up to maxEntries to each follower and returns how many in total.
func (s *Store) Replicate(maxEntries int) (shipped int, err error) {
	panic("todo replicate")
}

// Lag tells how far a node is behind its leader.
func (s *Store) Lag(node string) (int, error) {
	panic("todo lag")
}

// Failover promotes the most advanced follower of a partition whose leader is down.
func (s *Store) Failover(partition int) (Failover, error) {
	panic("todo failover")
}

// TruncatedEntries counts the lost entries Replicate has dropped from the nodes.
func (s *Store) TruncatedEntries() int {
	panic("todo truncated entries")
}
