package sharded

// ShardedClient places keys on a ring of shards with replicas, health tracking and a Bloom
// filter per shard.
type ShardedClient struct{}

// NewShardedClient returns a client over these shards, all of them healthy.
func NewShardedClient(shards map[string]Shard, virtualNodes, replicas, failureThreshold int) (*ShardedClient, error) {
	panic("todo client")
}

// Put writes to the healthy replicas and returns how many acknowledged.
func (c *ShardedClient) Put(key, value string) (int, error) {
	panic("todo put")
}

// Get returns the first value found on a healthy replica that may hold the key.
func (c *ShardedClient) Get(key string) (value string, found bool) {
	panic("todo get")
}

// Healthy returns the names of the healthy shards, sorted.
func (c *ShardedClient) Healthy() []string {
	panic("todo healthy")
}

// Probe pings the shards that are down and brings back those that answer.
func (c *ShardedClient) Probe() {
	panic("todo probe")
}

// SkippedByFilter counts the reads not sent to a shard because its filter ruled the key out.
func (c *ShardedClient) SkippedByFilter() int {
	panic("todo skipped")
}
