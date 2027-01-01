package hashring_test

import (
	"testing"

	"dojo/hashring"
)

func newRing(t *testing.T, virtualNodes int, nodes ...string) *hashring.HashRing {
	t.Helper()
	ring, err := hashring.NewHashRing(virtualNodes)
	if err != nil {
		t.Fatalf("NewHashRing(%d) failed: %v", virtualNodes, err)
	}
	for _, node := range nodes {
		if err := ring.Add(node); err != nil {
			t.Fatalf("Add(%q) failed: %v", node, err)
		}
	}
	return ring
}

func owner(t *testing.T, ring *hashring.HashRing, key string) string {
	t.Helper()
	node, err := ring.NodeFor(key)
	if err != nil {
		t.Fatalf("NodeFor(%q) failed: %v", key, err)
	}
	return node
}

func TestASingleNodeOwnsEveryKey(t *testing.T) {
	ring := newRing(t, 10, "cache-a")
	for _, key := range []string{"user:42", "user:43"} {
		if got := owner(t, ring, key); got != "cache-a" {
			t.Errorf("NodeFor(%q) = %q, want cache-a", key, got)
		}
	}
}

func TestTheSameKeyAlwaysLandsOnTheSameNode(t *testing.T) {
	ring := newRing(t, 50, "cache-a", "cache-b", "cache-c")
	if first, second := owner(t, ring, "session:7"), owner(t, ring, "session:7"); first != second {
		t.Errorf("session:7 moved from %q to %q", first, second)
	}
}
