package sharded

import (
	"cmp"
	"errors"
	"fmt"
	"slices"
)

// HashRing is a consistent hash ring with virtual nodes (the Hash Ring kata, solved).
type HashRing struct {
	virtualNodes int
	points       []point // always sorted by hash
	nodes        []string
}

type point struct {
	hash uint64
	node string
}

// NewHashRing returns an empty ring that places every node at virtualNodes points.
func NewHashRing(virtualNodes int) (*HashRing, error) {
	if virtualNodes < 1 {
		return nil, errors.New("at least one virtual node per node")
	}
	return &HashRing{virtualNodes: virtualNodes}, nil
}

// Add places the node at its virtual points.
func (r *HashRing) Add(node string) {
	if slices.Contains(r.nodes, node) {
		return
	}
	r.nodes = append(r.nodes, node)
	for i := range r.virtualNodes {
		r.points = append(r.points, point{Hash64(fmt.Sprintf("%s#%d", node, i)), node})
	}
	slices.SortFunc(r.points, func(a, b point) int { return cmp.Compare(a.hash, b.hash) })
}

// NodesFor returns the owner and the next distinct nodes clockwise.
func (r *HashRing) NodesFor(key string, count int) []string {
	start, _ := slices.BinarySearchFunc(r.points, Hash64(key), func(p point, hash uint64) int {
		return cmp.Compare(p.hash, hash)
	})
	wanted := min(count, len(r.nodes))
	found := make([]string, 0, wanted)
	for step := 0; len(found) < wanted; step++ {
		if node := r.points[(start+step)%len(r.points)].node; !slices.Contains(found, node) {
			found = append(found, node)
		}
	}
	return found
}
