package partitions

// Map assigns fixed partitions to nodes and rebalances them with as few moves as possible.
type Map struct{}

// NewMap returns a map without nodes.
func NewMap(partitions int) (*Map, error) {
	panic("todo partition map")
}

// PartitionFor returns the partition of a key: it never changes.
func (m *Map) PartitionFor(key string) int {
	panic("todo partition for a key")
}

// AddNode adds a node and returns the partitions moved to it.
func (m *Map) AddNode(node string) ([]Move, error) {
	panic("todo add node")
}

// RemoveNode removes a node and returns where its partitions went.
func (m *Map) RemoveNode(node string) ([]Move, error) {
	panic("todo remove node")
}

// OwnerOf returns the node that owns the partition.
func (m *Map) OwnerOf(partition int) (string, error) {
	panic("todo owner of a partition")
}

// NodeFor returns the node that owns the key.
func (m *Map) NodeFor(key string) (string, error) {
	panic("todo node for a key")
}

// Assignment returns every node with its partitions in ascending order.
func (m *Map) Assignment() map[string][]int {
	panic("todo assignment")
}
