package quorum_test

import (
	"testing"

	"dojo/quorum"
)

func TestAValueWrittenWithAQuorumCanBeRead(t *testing.T) {
	replicas := []*quorum.Replica{quorum.NewReplica(), quorum.NewReplica(), quorum.NewReplica()}
	store, err := quorum.NewStore(replicas, 2, 2)
	if err != nil {
		t.Fatal(err)
	}
	if !store.Overlapping() {
		t.Error("2 + 2 > 3: the quorums overlap")
	}
	if _, err := store.Put("cart:1", "book"); err != nil {
		t.Fatal(err)
	}
	if value, found, err := store.Get("cart:1"); err != nil || !found || value != "book" {
		t.Errorf("Get = %q, %v, %v; want book", value, found, err)
	}
}
