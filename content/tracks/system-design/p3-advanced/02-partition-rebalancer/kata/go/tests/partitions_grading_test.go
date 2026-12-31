package partitions_test

import (
	"fmt"
	"maps"
	"math/rand"
	"slices"
	"testing"

	"dojo/partitions"
)

type move = partitions.Move

func newMap(t *testing.T, count int, nodes ...string) *partitions.Map {
	t.Helper()
	cluster, err := partitions.NewMap(count)
	if err != nil {
		t.Fatalf("NewMap(%d) failed: %v", count, err)
	}
	for _, node := range nodes {
		add(t, cluster, node)
	}
	return cluster
}

func add(t *testing.T, cluster *partitions.Map, node string) []move {
	t.Helper()
	moves, err := cluster.AddNode(node)
	if err != nil {
		t.Fatalf("AddNode(%q) failed: %v", node, err)
	}
	return moves
}

func remove(t *testing.T, cluster *partitions.Map, node string) []move {
	t.Helper()
	moves, err := cluster.RemoveNode(node)
	if err != nil {
		t.Fatalf("RemoveNode(%q) failed: %v", node, err)
	}
	return moves
}

func wantMoves(t *testing.T, got []move, want ...move) {
	t.Helper()
	if !slices.Equal(got, want) {
		t.Errorf("moves = %v, want %v", got, want)
	}
}

func assertBalanced(t *testing.T, cluster *partitions.Map, count int) {
	t.Helper()
	owners := map[int]string{}
	smallest, largest := count, 0
	for node, owned := range cluster.Assignment() {
		smallest, largest = min(smallest, len(owned)), max(largest, len(owned))
		if !slices.IsSorted(owned) {
			t.Fatalf("the partitions of %s are not in ascending order: %v", node, owned)
		}
		for _, partition := range owned {
			if other, taken := owners[partition]; taken {
				t.Fatalf("partition %d has two owners, %s and %s", partition, other, node)
			}
			owners[partition] = node
			if owner, err := cluster.OwnerOf(partition); err != nil || owner != node {
				t.Fatalf("OwnerOf(%d) = %q, %v; Assignment says %s", partition, owner, err, node)
			}
		}
	}
	if len(owners) != count || largest-smallest > 1 {
		t.Fatalf("unbalanced: %v", cluster.Assignment())
	}
}

func TestTheWorkedExampleOfTheStatement(t *testing.T) {
	cluster := newMap(t, 6)
	wantMoves(t, add(t, cluster, "n1"))
	wantMoves(t, add(t, cluster, "n2"), move{5, "n1", "n2"}, move{4, "n1", "n2"}, move{3, "n1", "n2"})
	wantMoves(t, add(t, cluster, "n3"), move{2, "n1", "n3"}, move{5, "n2", "n3"})
	want := map[string][]int{"n1": {0, 1}, "n2": {3, 4}, "n3": {2, 5}}
	if got := cluster.Assignment(); !maps.EqualFunc(got, want, slices.Equal) {
		t.Errorf("Assignment() = %v, want %v", got, want)
	}
	wantMoves(t, remove(t, cluster, "n2"), move{3, "n2", "n1"}, move{4, "n2", "n3"})
}

func TestAddingANodeMovesPartitionsOnlyToItAndAsFewAsNeeded(t *testing.T) {
	cluster := newMap(t, 256, "node-1")
	for n := 2; n <= 9; n++ {
		node := fmt.Sprintf("node-%d", n)
		moves := add(t, cluster, node)
		if len(moves) != 256/n {
			t.Errorf("%d moves when adding %s, want %d", len(moves), node, 256/n)
		}
		for _, m := range moves {
			if m.To != node || m.From == node {
				t.Errorf("a partition moved between other nodes: %v", m)
			}
		}
		assertBalanced(t, cluster, 256)
	}
}

func TestRemovingANodeMovesOnlyItsPartitions(t *testing.T) {
	cluster := newMap(t, 64, "n1", "n2", "n3", "n4", "n5")
	before := cluster.Assignment()
	var moved []int
	for _, m := range remove(t, cluster, "n3") {
		if m.From != "n3" {
			t.Errorf("a partition moved between other nodes: %v", m)
		}
		moved = append(moved, m.Partition)
	}
	if !slices.Equal(moved, before["n3"]) {
		t.Errorf("moved %v, want %v", moved, before["n3"])
	}
	after := cluster.Assignment()
	for _, node := range []string{"n1", "n2", "n4", "n5"} {
		for _, partition := range before[node] {
			if !slices.Contains(after[node], partition) {
				t.Errorf("%s lost partition %d", node, partition)
			}
		}
	}
	assertBalanced(t, cluster, 64)
}

func TestKeysKeepTheirPartitionAndMoveOnlyWithIt(t *testing.T) {
	cluster := newMap(t, 32, "a", "b")
	before := map[string]string{}
	for i := range 2000 {
		key := fmt.Sprintf("user-%d", i)
		before[key], _ = cluster.NodeFor(key)
	}
	moved := map[int]bool{}
	for _, m := range add(t, cluster, "c") {
		moved[m.Partition] = true
	}
	for key, node := range before {
		partition := int(partitions.Hash64(key) % 32)
		if got := cluster.PartitionFor(key); got != partition {
			t.Fatalf("PartitionFor(%q) = %d, want %d", key, got, partition)
		}
		if now, err := cluster.NodeFor(key); err != nil || (now != node) != moved[partition] {
			t.Fatalf("%s went from %s to %s (%v)", key, node, now, err)
		}
	}
}

func TestAnySequenceOfJoinsAndLeavesStaysBalanced(t *testing.T) {
	random := rand.New(rand.NewSource(7))
	cluster := newMap(t, 100)
	var nodes []string
	for step := range 200 {
		if len(nodes) < 2 || (len(nodes) < 12 && random.Intn(2) == 0) {
			nodes = append(nodes, fmt.Sprintf("n%d", step))
			add(t, cluster, nodes[len(nodes)-1])
		} else {
			i := random.Intn(len(nodes))
			remove(t, cluster, nodes[i])
			nodes = slices.Delete(nodes, i, i+1)
		}
		assertBalanced(t, cluster, 100)
	}
}

func TestMoreNodesThanPartitionsLeaveSomeNodesEmpty(t *testing.T) {
	cluster := newMap(t, 2, "a", "b")
	wantMoves(t, add(t, cluster, "c"))
	if owned, found := cluster.Assignment()["c"]; !found || len(owned) != 0 {
		t.Errorf("c should be in the assignment without partitions, got %v, %v", owned, found)
	}
	assertBalanced(t, cluster, 2)
	wantMoves(t, remove(t, cluster, "c"))
}

func TestChangingTheAnswerOfAssignmentChangesNothing(t *testing.T) {
	cluster := newMap(t, 4, "a", "b")
	cluster.Assignment()["a"][0] = 99
	if got := cluster.Assignment()["a"]; !slices.Equal(got, []int{0, 1}) {
		t.Errorf("a owns %v, want [0 1]", got)
	}
}

func TestInvalidOperationsAreRefused(t *testing.T) {
	if _, err := partitions.NewMap(0); err == nil {
		t.Error("a map needs at least one partition")
	}
	cluster := newMap(t, 8)
	if _, err := cluster.OwnerOf(0); err == nil {
		t.Error("without nodes there is no owner")
	}
	add(t, cluster, "a")
	if _, err := cluster.AddNode("a"); err == nil {
		t.Error("a node cannot be added twice")
	}
	if _, err := cluster.RemoveNode("ghost"); err == nil {
		t.Error("an unknown node cannot be removed")
	}
	for _, partition := range []int{8, -1} {
		if _, err := cluster.OwnerOf(partition); err == nil {
			t.Errorf("there is no partition %d", partition)
		}
	}
	if _, err := cluster.RemoveNode("a"); err == nil {
		t.Error("the last node cannot be removed")
	}
}
