package partitions_test

import (
	"slices"
	"testing"

	"dojo/partitions"
)

func TestTheFirstNodeOwnsEveryPartition(t *testing.T) {
	cluster, err := partitions.NewMap(4)
	if err != nil {
		t.Fatal(err)
	}
	if moves, err := cluster.AddNode("n1"); err != nil || len(moves) != 0 {
		t.Errorf("AddNode(n1) = %v, %v; want no moves", moves, err)
	}
	if owner, err := cluster.OwnerOf(3); err != nil || owner != "n1" {
		t.Errorf("OwnerOf(3) = %q, %v; want n1", owner, err)
	}
}

func TestASecondNodeTakesHalfThePartitions(t *testing.T) {
	cluster, err := partitions.NewMap(4)
	if err != nil {
		t.Fatal(err)
	}
	if _, err := cluster.AddNode("n1"); err != nil {
		t.Fatal(err)
	}
	want := []partitions.Move{{Partition: 3, From: "n1", To: "n2"}, {Partition: 2, From: "n1", To: "n2"}}
	if moves, err := cluster.AddNode("n2"); err != nil || !slices.Equal(moves, want) {
		t.Errorf("AddNode(n2) = %v, %v; want %v", moves, err, want)
	}
}
