package hashring_test

import (
	"fmt"
	"maps"
	"slices"
	"testing"

	"dojo/hashring"
)

const keys = 20_000

func ringOf(t *testing.T, virtualNodes int, nodes ...string) *hashring.HashRing {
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

func owners(t *testing.T, ring *hashring.HashRing) []string {
	t.Helper()
	result := make([]string, keys)
	for i := range result {
		node, err := ring.NodeFor(fmt.Sprintf("key-%d", i))
		if err != nil {
			t.Fatalf("NodeFor failed: %v", err)
		}
		result[i] = node
	}
	return result
}

// clockwise lists the nodes of a ring with one point each, in the order met from the key's point.
func clockwise(key string, nodes ...string) []string {
	points := map[uint64]string{}
	for _, node := range nodes {
		points[hashring.Hash64(node+"#0")] = node
	}
	h := hashring.Hash64(key)
	var after, before []string
	for _, point := range slices.Sorted(maps.Keys(points)) {
		if point >= h {
			after = append(after, points[point])
		} else {
			before = append(before, points[point])
		}
	}
	return append(after, before...)
}

func TestInvalidRingsAndEmptyRingsAreRefused(t *testing.T) {
	if _, err := hashring.NewHashRing(0); err == nil {
		t.Error("a ring needs at least one virtual node")
	}
	ring := ringOf(t, 10)
	if _, err := ring.NodeFor("k"); err == nil {
		t.Error("an empty ring has no owner")
	}
	for _, name := range []string{"", " "} {
		if err := ring.Add(name); err == nil {
			t.Errorf("Add(%q) should be refused", name)
		}
	}
}

func TestWithOnePointPerNodeTheOwnerIsTheNextPointClockwise(t *testing.T) {
	ring := ringOf(t, 1, "a", "b", "c")
	for i := range 200 {
		key := fmt.Sprintf("k%d", i)
		if got, _ := ring.NodeFor(key); got != clockwise(key, "a", "b", "c")[0] {
			t.Errorf("owner of %s = %q, want %q", key, got, clockwise(key, "a", "b", "c")[0])
		}
	}
}

func TestTheLoadIsSpreadEvenlyWithVirtualNodes(t *testing.T) {
	counts := map[string]int{}
	for _, node := range owners(t, ringOf(t, 200, "n1", "n2", "n3", "n4")) {
		counts[node]++
	}
	if len(counts) != 4 {
		t.Fatalf("%d nodes own keys, want 4", len(counts))
	}
	for node, count := range counts {
		if share := float64(count) / keys; share < 0.18 || share > 0.32 {
			t.Errorf("%s owns %.2f of the keys", node, share)
		}
	}
}

func TestAddingANodeMovesFewKeysAndOnlyToTheNewNode(t *testing.T) {
	ring := ringOf(t, 200, "n1", "n2", "n3")
	before := owners(t, ring)
	if err := ring.Add("n4"); err != nil {
		t.Fatal(err)
	}
	moved := 0
	for i, node := range owners(t, ring) {
		if node == before[i] {
			continue
		}
		moved++
		if node != "n4" {
			t.Fatalf("key-%d moved between old nodes, to %s", i, node)
		}
	}
	if share := float64(moved) / keys; share < 0.15 || share > 0.35 {
		t.Errorf("moved %.2f of the keys", share)
	}
}

func TestRemovingANodeMovesOnlyItsOwnKeys(t *testing.T) {
	ring := ringOf(t, 200, "n1", "n2", "n3", "n4")
	before := owners(t, ring)
	ring.Remove("n2")
	for i, node := range owners(t, ring) {
		if node == "n2" || (before[i] != "n2" && node != before[i]) {
			t.Fatalf("key-%d went from %s to %s", i, before[i], node)
		}
	}
	if got := ring.Nodes(); !slices.Equal(got, []string{"n1", "n3", "n4"}) {
		t.Errorf("Nodes() = %v", got)
	}
}

func TestAddingTwiceAndRemovingUnknownNodesChangeNothing(t *testing.T) {
	ring := ringOf(t, 100, "n2", "n1")
	before := owners(t, ring)
	if err := ring.Add("n1"); err != nil {
		t.Errorf("adding a node twice changes nothing, got %v", err)
	}
	ring.Remove("ghost")
	if !slices.Equal(before, owners(t, ring)) {
		t.Error("some keys changed owner")
	}
	ring.Nodes()[0] = "x"
	if got := ring.Nodes(); !slices.Equal(got, []string{"n1", "n2"}) {
		t.Errorf("Nodes() = %v: callers cannot change the ring through it", got)
	}
	ring.Remove("n1")
	ring.Remove("n2")
	if _, err := ring.NodeFor("k"); err == nil {
		t.Error("an empty ring has no owner")
	}
}

func TestReplicasAreTheNextDistinctNodesClockwise(t *testing.T) {
	ring := ringOf(t, 50, "n1", "n2", "n3", "n4", "n5")
	for i := range 500 {
		key := fmt.Sprintf("item-%d", i)
		replicas, err := ring.NodesFor(key, 3)
		if err != nil || len(replicas) != 3 {
			t.Fatalf("NodesFor(%q, 3) = %v, %v", key, replicas, err)
		}
		first, _ := ring.NodeFor(key)
		if replicas[0] != first {
			t.Errorf("the owner %s comes first, got %v", first, replicas)
		}
		if replicas[0] == replicas[1] || replicas[1] == replicas[2] || replicas[0] == replicas[2] {
			t.Errorf("replicas must be distinct: %v", replicas)
		}
	}
	if all, _ := ring.NodesFor("x", 9); len(all) != 5 {
		t.Errorf("never more than the nodes there are, got %v", all)
	}
	if none, err := ring.NodesFor("x", 0); err != nil || len(none) != 0 {
		t.Errorf("NodesFor(x, 0) = %v, %v", none, err)
	}
	if _, err := ring.NodesFor("x", -1); err == nil {
		t.Error("a negative count should be refused")
	}
}

func TestReplicasFollowTheRingOrder(t *testing.T) {
	ring := ringOf(t, 1, "a", "b", "c", "d")
	for i := range 50 {
		key := fmt.Sprintf("key-%d", i)
		if got, _ := ring.NodesFor(key, 3); !slices.Equal(got, clockwise(key, "a", "b", "c", "d")[:3]) {
			t.Errorf("NodesFor(%q, 3) = %v, want %v", key, got, clockwise(key, "a", "b", "c", "d")[:3])
		}
	}
}
