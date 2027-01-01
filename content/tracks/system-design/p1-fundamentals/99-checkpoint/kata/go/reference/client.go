package sharded

import (
	"errors"
	"fmt"
	"slices"
)

// ShardedClient places keys on a ring of shards with replicas, health tracking and a Bloom
// filter per shard.
type ShardedClient struct {
	states           map[string]*shardState
	ring             *HashRing
	replicas         int
	failureThreshold int
	skipped          int
}

type shardState struct {
	shard    Shard
	filter   *BloomFilter
	failures int
	down     bool
}

// NewShardedClient returns a client over these shards, all of them healthy.
func NewShardedClient(shards map[string]Shard, virtualNodes, replicas, failureThreshold int) (*ShardedClient, error) {
	if len(shards) == 0 || replicas < 1 || failureThreshold < 1 {
		return nil, errors.New("need shards, at least one replica and a threshold of at least 1")
	}
	ring, err := NewHashRing(virtualNodes)
	if err != nil {
		return nil, err
	}
	states := make(map[string]*shardState, len(shards))
	for name, shard := range shards {
		ring.Add(name)
		states[name] = &shardState{shard: shard, filter: ForCapacity(100_000, 0.01)}
	}
	return &ShardedClient{states: states, ring: ring, replicas: replicas, failureThreshold: failureThreshold}, nil
}

// Put writes to the healthy replicas and returns how many acknowledged.
func (c *ShardedClient) Put(key, value string) (int, error) {
	acks := 0
	for _, state := range c.healthyReplicas(key) {
		if err := state.shard.Put(key, value); err != nil {
			c.failed(state)
			continue
		}
		state.failures = 0
		state.filter.Add(key)
		acks++
	}
	if acks == 0 {
		return 0, fmt.Errorf("put %s: %w", key, ErrUnavailable)
	}
	return acks, nil
}

// Get returns the first value found on a healthy replica that may hold the key.
func (c *ShardedClient) Get(key string) (value string, found bool) {
	for _, state := range c.healthyReplicas(key) {
		if !state.filter.MightContain(key) {
			c.skipped++
			continue
		}
		value, found, err := state.shard.Get(key)
		if err != nil {
			c.failed(state)
			continue
		}
		state.failures = 0
		if found {
			return value, true
		}
	}
	return "", false
}

// Healthy returns the names of the healthy shards, sorted.
func (c *ShardedClient) Healthy() []string {
	var names []string
	for name, state := range c.states {
		if !state.down {
			names = append(names, name)
		}
	}
	slices.Sort(names)
	return names
}

// Probe pings the shards that are down and brings back those that answer.
func (c *ShardedClient) Probe() {
	for _, state := range c.states {
		if state.down && state.shard.Ping() {
			state.down = false
			state.failures = 0
		}
	}
}

// SkippedByFilter counts the reads not sent to a shard because its filter ruled the key out.
func (c *ShardedClient) SkippedByFilter() int {
	return c.skipped
}

func (c *ShardedClient) healthyReplicas(key string) []*shardState {
	var states []*shardState
	for _, name := range c.ring.NodesFor(key, c.replicas) {
		if state := c.states[name]; !state.down {
			states = append(states, state)
		}
	}
	return states
}

func (c *ShardedClient) failed(state *shardState) {
	state.failures++
	if state.failures >= c.failureThreshold {
		state.down = true
	}
}
