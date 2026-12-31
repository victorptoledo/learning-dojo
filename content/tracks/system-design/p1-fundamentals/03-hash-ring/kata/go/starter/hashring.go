package hashring

// HashRing is a consistent hash ring with virtual nodes.
type HashRing struct{}

// NewHashRing returns an empty ring that places every node at virtualNodes points.
func NewHashRing(virtualNodes int) (*HashRing, error) {
	panic("todo ring")
}

// Add places the node at its virtual points. Adding it twice changes nothing.
func (r *HashRing) Add(node string) error {
	panic("todo add")
}

// Remove deletes the node's points; an unknown node is ignored.
func (r *HashRing) Remove(node string) {
	panic("todo remove")
}

// Nodes returns the node names, sorted.
func (r *HashRing) Nodes() []string {
	panic("todo nodes")
}

// NodeFor returns the first node at or after the key's point, wrapping around.
func (r *HashRing) NodeFor(key string) (string, error) {
	panic("todo node for a key")
}

// NodesFor returns the owner and the next distinct nodes clockwise: the replicas of the key.
func (r *HashRing) NodesFor(key string, count int) ([]string, error) {
	panic("todo replicas of a key")
}
