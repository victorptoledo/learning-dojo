package replicated

import (
	"errors"
	"fmt"
	"slices"
)

// Store is a partitioned key-value store with asynchronous followers and session guarantees.
type Store struct {
	groups    []*group
	truncated int
}

// NewStore returns a store in which partition i is served by partitions[i].
func NewStore(partitions [][]*Node) (*Store, error) {
	if len(partitions) == 0 {
		return nil, errors.New("at least one partition is required")
	}
	store := &Store{}
	names := map[string]bool{}
	for i, nodes := range partitions {
		if len(nodes) == 0 {
			return nil, fmt.Errorf("partition %d needs at least one node", i)
		}
		for _, node := range nodes {
			if names[node.Name] {
				return nil, fmt.Errorf("node %s appears twice", node.Name)
			}
			names[node.Name] = true
		}
		store.groups = append(store.groups, &group{slices.Clone(nodes), nodes[0], []int{0}})
	}
	return store, nil
}

// PartitionFor returns the partition of a key.
func (s *Store) PartitionFor(key string) int {
	return int(Hash64(key) % uint64(len(s.groups)))
}

// LeaderOf returns the name of the partition's leader.
func (s *Store) LeaderOf(partition int) (string, error) {
	g, err := s.group(partition)
	if err != nil {
		return "", err
	}
	return g.leader.Name, nil
}

// EpochOf returns the partition's current epoch.
func (s *Store) EpochOf(partition int) (int, error) {
	g, err := s.group(partition)
	if err != nil {
		return 0, err
	}
	return g.epoch(), nil
}

// Put appends on the leader and returns the position.
func (s *Store) Put(session *Session, key, value string) (position int, err error) {
	partition := s.PartitionFor(key)
	g := s.groups[partition]
	if _, err := g.seen(session, partition); err != nil {
		return 0, err
	}
	if g.leader.Down {
		return 0, ErrLeaderUnavailable
	}
	entry, err := g.leader.Append(g.epoch(), key, value)
	if err != nil {
		return 0, err
	}
	session.Advance(partition, Token{entry.Epoch, entry.Position})
	return entry.Position, nil
}

// Get reads from the first follower that keeps the session's guarantees, or from the leader.
func (s *Store) Get(session *Session, key string) (value string, found bool, err error) {
	partition := s.PartitionFor(key)
	g := s.groups[partition]
	seen, err := g.seen(session, partition)
	if err != nil {
		return "", false, err
	}
	node := g.leader
	for _, follower := range g.followers() {
		if g.usable(follower) && follower.Position() >= seen {
			node = follower
			break
		}
	}
	if node.Down {
		return "", false, ErrLeaderUnavailable
	}
	value, found, err = node.Get(key)
	if err != nil {
		return "", false, err
	}
	session.Advance(partition, Token{g.epoch(), max(seen, node.Position())})
	return value, found, nil
}

// Replicate ships up to maxEntries to each follower and returns how many in total.
func (s *Store) Replicate(maxEntries int) (shipped int, err error) {
	if maxEntries < 1 {
		return 0, errors.New("maxEntries must be at least 1")
	}
	for _, g := range s.groups {
		if g.leader.Down {
			continue
		}
		for _, node := range g.followers() {
			if !g.usable(node) {
				dropped, err := node.TruncateTo(g.survived(node.LastEpoch()))
				if err != nil {
					return shipped, err
				}
				s.truncated += dropped
			}
			entries, err := g.leader.EntriesAfter(node.Position(), maxEntries)
			if err != nil {
				return shipped, err
			}
			for _, entry := range entries {
				if err := node.Apply(entry); err != nil {
					return shipped, err
				}
				shipped++
			}
		}
	}
	return shipped, nil
}

// Lag tells how far a node is behind its leader.
func (s *Store) Lag(node string) (int, error) {
	for _, g := range s.groups {
		for _, candidate := range g.nodes {
			if candidate.Name == node {
				return max(0, g.leader.Position()-candidate.Position()), nil
			}
		}
	}
	return 0, fmt.Errorf("unknown node %q", node)
}

// Failover promotes the most advanced follower of a partition whose leader is down.
func (s *Store) Failover(partition int) (Failover, error) {
	g, err := s.group(partition)
	if err != nil {
		return Failover{}, err
	}
	old := g.leader
	if !old.Down {
		return Failover{}, fmt.Errorf("the leader of partition %d is up", partition)
	}
	var next *Node
	for _, node := range g.followers() {
		if g.usable(node) && (next == nil || node.Position() > next.Position()) {
			next = node
		}
	}
	if next == nil {
		return Failover{}, ErrLeaderUnavailable
	}
	g.starts = append(g.starts, next.Position())
	g.leader = next
	return Failover{
		Partition:  partition,
		OldLeader:  old.Name,
		NewLeader:  next.Name,
		Epoch:      g.epoch(),
		LostWrites: max(0, old.Position()-next.Position()),
	}, nil
}

// TruncatedEntries counts the lost entries Replicate has dropped from the nodes.
func (s *Store) TruncatedEntries() int {
	return s.truncated
}

func (s *Store) group(partition int) (*group, error) {
	if partition < 0 || partition >= len(s.groups) {
		return nil, fmt.Errorf("no partition %d", partition)
	}
	return s.groups[partition], nil
}
