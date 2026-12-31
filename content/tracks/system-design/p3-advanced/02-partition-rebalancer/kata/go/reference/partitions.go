package partitions

import (
	"cmp"
	"errors"
	"fmt"
	"maps"
	"slices"
)

// Map assigns fixed partitions to nodes and rebalances them with as few moves as possible.
type Map struct {
	owner []string         // by partition
	owned map[string][]int // ascending partitions of each node
}

// NewMap returns a map without nodes.
func NewMap(partitions int) (*Map, error) {
	if partitions < 1 {
		return nil, errors.New("at least one partition")
	}
	return &Map{owner: make([]string, partitions), owned: map[string][]int{}}, nil
}

// PartitionFor returns the partition of a key: it never changes.
func (m *Map) PartitionFor(key string) int {
	return int(Hash64(key) % uint64(len(m.owner)))
}

// AddNode adds a node and returns the partitions moved to it.
func (m *Map) AddNode(node string) ([]Move, error) {
	if _, found := m.owned[node]; found {
		return nil, fmt.Errorf("%s is already in the cluster", node)
	}
	if len(m.owned) == 0 {
		m.owned[node] = nil
		for partition := range m.owner {
			m.give(partition, node)
		}
		return nil, nil
	}
	var moves []Move
	for range len(m.owner) / (len(m.owned) + 1) {
		donor := m.best(func(load, best int) int { return cmp.Compare(best, load) })
		last := len(m.owned[donor]) - 1
		moves = append(moves, Move{m.owned[donor][last], donor, node})
		m.owned[donor] = m.owned[donor][:last]
	}
	m.owned[node] = nil
	for _, move := range moves {
		m.give(move.Partition, node)
	}
	return moves, nil
}

// RemoveNode removes a node and returns where its partitions went.
func (m *Map) RemoveNode(node string) ([]Move, error) {
	leaving, found := m.owned[node]
	if !found {
		return nil, fmt.Errorf("%s is not in the cluster", node)
	}
	if len(m.owned) == 1 {
		return nil, errors.New("cannot remove the last node")
	}
	delete(m.owned, node)
	var moves []Move
	for _, partition := range leaving { // ascending
		receiver := m.best(func(load, best int) int { return cmp.Compare(load, best) })
		m.give(partition, receiver)
		moves = append(moves, Move{partition, node, receiver})
	}
	return moves, nil
}

// best returns the node whose load sorts first, the smallest name on ties.
func (m *Map) best(compare func(load, best int) int) string {
	return slices.MinFunc(slices.Collect(maps.Keys(m.owned)), func(a, b string) int {
		return cmp.Or(compare(len(m.owned[a]), len(m.owned[b])), cmp.Compare(a, b))
	})
}

// OwnerOf returns the node that owns the partition.
func (m *Map) OwnerOf(partition int) (string, error) {
	if partition < 0 || partition >= len(m.owner) {
		return "", fmt.Errorf("no partition %d", partition)
	}
	if len(m.owned) == 0 {
		return "", errors.New("the cluster has no nodes")
	}
	return m.owner[partition], nil
}

// NodeFor returns the node that owns the key.
func (m *Map) NodeFor(key string) (string, error) {
	return m.OwnerOf(m.PartitionFor(key))
}

// Assignment returns every node with its partitions in ascending order.
func (m *Map) Assignment() map[string][]int {
	assignment := make(map[string][]int, len(m.owned))
	for node, partitions := range m.owned {
		assignment[node] = slices.Clone(partitions)
	}
	return assignment
}

func (m *Map) give(partition int, node string) {
	at, _ := slices.BinarySearch(m.owned[node], partition)
	m.owned[node] = slices.Insert(m.owned[node], at, partition)
	m.owner[partition] = node
}
