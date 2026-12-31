package replicated

import (
	"fmt"
	"slices"
)

// LogEntry is one write in a partition's replication log: positions are 1, 2, 3, ...
type LogEntry struct {
	Epoch, Position int
	Key, Value      string
}

// Node is a copy of one partition: its replication log and the data the log produces. The
// leader appends; followers apply the leader's entries in order.
type Node struct {
	Name  string
	Down  bool
	Reads int
	log   []LogEntry
	data  map[string]string
}

// NewNode returns an empty node that is up.
func NewNode(name string) *Node { return &Node{Name: name, data: map[string]string{}} }

// Position is the one of the last entry in this node's log (0 when empty).
func (n *Node) Position() int { return len(n.log) }

// LastEpoch is the epoch of the last entry in this node's log (0 when empty).
func (n *Node) LastEpoch() int {
	if len(n.log) == 0 {
		return 0
	}
	return n.log[len(n.log)-1].Epoch
}

// Append writes the next entry of the log, in the given epoch, as a leader.
func (n *Node) Append(epoch int, key, value string) (LogEntry, error) {
	entry := LogEntry{Epoch: epoch, Position: len(n.log) + 1, Key: key, Value: value}
	return entry, n.Apply(entry)
}

// Apply adds the leader's entry that comes right after this node's position, as a follower.
func (n *Node) Apply(entry LogEntry) error {
	if n.Down {
		return ErrNodeDown
	}
	if entry.Position != len(n.log)+1 {
		return fmt.Errorf("%s is at %d and cannot apply entry %d", n.Name, len(n.log), entry.Position)
	}
	n.log = append(n.log, entry)
	n.data[entry.Key] = entry.Value
	return nil
}

// EntriesAfter returns up to limit entries after a position, in order.
func (n *Node) EntriesAfter(position, limit int) ([]LogEntry, error) {
	if n.Down {
		return nil, ErrNodeDown
	}
	from := min(position, len(n.log))
	return slices.Clone(n.log[from:min(from+limit, len(n.log))]), nil
}

// Get reads a key.
func (n *Node) Get(key string) (value string, found bool, err error) {
	if n.Down {
		return "", false, ErrNodeDown
	}
	n.Reads++
	value, found = n.data[key]
	return value, found, nil
}

// TruncateTo drops every entry after a position and rebuilds the data; it returns how many went.
func (n *Node) TruncateTo(position int) (dropped int, err error) {
	if n.Down {
		return 0, ErrNodeDown
	}
	position = min(position, len(n.log))
	dropped = len(n.log) - position
	n.log = n.log[:position]
	clear(n.data)
	for _, entry := range n.log {
		n.data[entry.Key] = entry.Value
	}
	return dropped, nil
}
