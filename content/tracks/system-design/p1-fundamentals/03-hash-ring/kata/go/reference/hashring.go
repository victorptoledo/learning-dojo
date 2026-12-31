package hashring

import (
	"cmp"
	"errors"
	"fmt"
	"slices"
	"strings"
)

// HashRing is a consistent hash ring with virtual nodes.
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

// Add places the node at its virtual points. Adding it twice changes nothing.
func (r *HashRing) Add(node string) error {
	if strings.TrimSpace(node) == "" {
		return errors.New("a node needs a name")
	}
	if slices.Contains(r.nodes, node) {
		return nil
	}
	r.nodes = append(r.nodes, node)
	slices.Sort(r.nodes)
	for i := range r.virtualNodes {
		r.points = append(r.points, point{Hash64(fmt.Sprintf("%s#%d", node, i)), node})
	}
	slices.SortFunc(r.points, func(a, b point) int { return cmp.Compare(a.hash, b.hash) })
	return nil
}

// Remove deletes the node's points; an unknown node is ignored.
func (r *HashRing) Remove(node string) {
	r.nodes = slices.DeleteFunc(r.nodes, func(name string) bool { return name == node })
	r.points = slices.DeleteFunc(r.points, func(p point) bool { return p.node == node })
}

// Nodes returns the node names, sorted.
func (r *HashRing) Nodes() []string {
	return slices.Clone(r.nodes)
}

// NodeFor returns the first node at or after the key's point, wrapping around.
func (r *HashRing) NodeFor(key string) (string, error) {
	if len(r.points) == 0 {
		return "", errors.New("the ring has no nodes")
	}
	return r.points[r.start(key)].node, nil
}

// NodesFor returns the owner and the next distinct nodes clockwise: the replicas of the key.
func (r *HashRing) NodesFor(key string, count int) ([]string, error) {
	if count < 0 {
		return nil, errors.New("count cannot be negative")
	}
	wanted := min(count, len(r.nodes))
	found := make([]string, 0, wanted)
	start := r.start(key)
	for step := 0; len(found) < wanted; step++ {
		node := r.points[(start+step)%len(r.points)].node
		if !slices.Contains(found, node) {
			found = append(found, node)
		}
	}
	return found, nil
}

// start is the index of the first point at or after the key's, or 0 past the end.
func (r *HashRing) start(key string) int {
	index, _ := slices.BinarySearchFunc(r.points, Hash64(key), func(p point, hash uint64) int {
		return cmp.Compare(p.hash, hash)
	})
	if index == len(r.points) {
		return 0
	}
	return index
}
