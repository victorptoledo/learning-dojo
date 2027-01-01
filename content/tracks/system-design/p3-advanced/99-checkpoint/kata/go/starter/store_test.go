package replicated_test

import (
	"errors"
	"testing"

	"dojo/replicated"
)

func TestYouReadYourOwnWriteEvenBeforeItIsReplicated(t *testing.T) {
	leader, follower := replicated.NewNode("a1"), replicated.NewNode("a2")
	store, err := replicated.NewStore([][]*replicated.Node{{leader, follower}})
	if err != nil {
		t.Fatal(err)
	}
	ada := replicated.NewSession()
	if position, err := store.Put(ada, "profile:ada", "v1"); err != nil || position != 1 {
		t.Fatalf("Put = %d, %v; want position 1", position, err)
	}
	if value, found, err := store.Get(ada, "profile:ada"); err != nil || !found || value != "v1" {
		t.Errorf("Get = %q, %v, %v; the follower is behind: ask the leader", value, found, err)
	}
	if _, found, err := store.Get(replicated.NewSession(), "profile:ada"); err != nil || found {
		t.Errorf("found = %v, %v; a new session may read a stale follower", found, err)
	}
	if shipped, err := store.Replicate(10); err != nil || shipped != 1 {
		t.Errorf("Replicate = %d, %v; want 1 entry", shipped, err)
	}
	reads := leader.Reads
	if value, _, err := store.Get(ada, "profile:ada"); err != nil || value != "v1" || leader.Reads != reads {
		t.Errorf("Get = %q, %v; a caught-up follower answers now", value, err)
	}
}

func TestFailoverReportsWhatWasLost(t *testing.T) {
	leader, follower := replicated.NewNode("a1"), replicated.NewNode("a2")
	store, err := replicated.NewStore([][]*replicated.Node{{leader, follower}})
	if err != nil {
		t.Fatal(err)
	}
	session := replicated.NewSession()
	if _, err := store.Put(session, "k", "1"); err != nil { // never replicated
		t.Fatal(err)
	}
	leader.Down = true
	want := replicated.Failover{Partition: 0, OldLeader: "a1", NewLeader: "a2", Epoch: 2, LostWrites: 1}
	if got, err := store.Failover(0); err != nil || got != want {
		t.Errorf("Failover(0) = %+v, %v; want %+v", got, err, want)
	}
	if _, _, err := store.Get(session, "k"); !errors.Is(err, replicated.ErrLostWrite) {
		t.Errorf("Get returned %v; the write this session saw is gone", err)
	}
}
