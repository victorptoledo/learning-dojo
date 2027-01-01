package quorum_test

import (
	"errors"
	"testing"

	"dojo/quorum"
)

func cluster(t *testing.T, w, r int) (*quorum.Store, []*quorum.Replica) {
	t.Helper()
	replicas := []*quorum.Replica{quorum.NewReplica(), quorum.NewReplica(), quorum.NewReplica()}
	store, err := quorum.NewStore(replicas, w, r)
	if err != nil {
		t.Fatalf("NewStore(3 replicas, %d, %d) failed: %v", w, r, err)
	}
	return store, replicas
}

func wantPut(t *testing.T, store *quorum.Store, key, value string, version int) {
	t.Helper()
	if got, err := store.Put(key, value); err != nil || got != version {
		t.Fatalf("Put(%q, %q) = %d, %v; want version %d", key, value, got, err, version)
	}
}

func wantGet(t *testing.T, store *quorum.Store, key, value string) {
	t.Helper()
	if got, found, err := store.Get(key); err != nil || !found || got != value {
		t.Fatalf("Get(%q) = %q, %v, %v; want %q", key, got, found, err, value)
	}
}

func wantStored(t *testing.T, replica *quorum.Replica, key string, want quorum.Versioned) {
	t.Helper()
	if got := replica.Stored(key); got != want {
		t.Errorf("the replica holds %+v, want %+v", got, want)
	}
}

func TestOverlapIsWPlusRGreaterThanN(t *testing.T) {
	for quorums, want := range map[[2]int]bool{{2, 2}: true, {3, 1}: true, {1, 1}: false, {1, 2}: false} {
		store, _ := cluster(t, quorums[0], quorums[1])
		if store.Overlapping() != want {
			t.Errorf("W, R = %v: Overlapping() = %v", quorums, !want)
		}
	}
}

func TestVersionsGrowAndWritesReachEveryReplicaThatIsUp(t *testing.T) {
	store, replicas := cluster(t, 2, 2)
	wantPut(t, store, "k", "a", 1)
	wantPut(t, store, "k", "b", 2)
	for _, replica := range replicas {
		wantStored(t, replica, "k", quorum.Versioned{Value: "b", Version: 2})
	}
}

func TestAWriteSucceedsWithWAcknowledgementsAndFailsBelow(t *testing.T) {
	store, r := cluster(t, 2, 2)
	r[0].Down = true
	wantPut(t, store, "k", "a", 1)
	r[1].Down = true
	if _, err := store.Put("k", "b"); !errors.Is(err, quorum.ErrQuorumNotReached) {
		t.Errorf("Put with one replica up returned %v, want ErrQuorumNotReached", err)
	}
	wantStored(t, r[2], "k", quorum.Versioned{Value: "b", Version: 2}) // not rolled back
	wantStored(t, r[0], "k", quorum.Versioned{})
	r[0].Down, r[1].Down = false, false
	wantPut(t, store, "k", "c", 3) // failed writes still use up a version
}

func TestOverlappingQuorumsHideAFailedReplicaAndRepairIt(t *testing.T) {
	store, r := cluster(t, 2, 2)
	r[0].Down = true
	wantPut(t, store, "cart", "2 books", 1)
	r[0].Down, r[1].Down = false, true
	wantGet(t, store, "cart", "2 books") // r2 is in both quorums
	wantStored(t, r[0], "cart", quorum.Versioned{Value: "2 books", Version: 1})
	if store.ReadRepairs() != 1 {
		t.Errorf("ReadRepairs() = %d, want 1", store.ReadRepairs())
	}
}

func TestWithoutOverlapAReadCanBeStale(t *testing.T) {
	store, r := cluster(t, 1, 1)
	wantPut(t, store, "price", "10", 1)
	r[1].Down, r[2].Down = true, true
	wantPut(t, store, "price", "12", 2)
	r[0].Down, r[1].Down, r[2].Down = true, false, false
	wantGet(t, store, "price", "10") // W + R = 2 is not more than N = 3
}

func TestAReadAsksOnlyRReplicasInOrder(t *testing.T) {
	store, r := cluster(t, 3, 2)
	wantPut(t, store, "k", "v", 1)
	wantGet(t, store, "k", "v")
	if r[0].Reads != 1 || r[1].Reads != 1 || r[2].Reads != 0 {
		t.Errorf("reads = %d, %d, %d; two answers are enough", r[0].Reads, r[1].Reads, r[2].Reads)
	}
	r[0].Down = true
	wantGet(t, store, "k", "v")
	if r[1].Reads != 2 || r[2].Reads != 1 {
		t.Errorf("reads = %d, %d; the next replica replaces the one that is down", r[1].Reads, r[2].Reads)
	}
}

func TestReadRepairFixesOnlyStaleOrMissingAnswers(t *testing.T) {
	store, r := cluster(t, 1, 3)
	wantPut(t, store, "k", "old", 1)
	r[1].Down, r[2].Down = true, true
	wantPut(t, store, "k", "new", 2)
	r[1].Down, r[2].Down = false, false
	writes := r[0].Writes
	for range 2 { // the second read finds nothing left to repair
		wantGet(t, store, "k", "new")
		if store.ReadRepairs() != 2 {
			t.Errorf("ReadRepairs() = %d, want 2", store.ReadRepairs())
		}
	}
	if r[0].Writes != writes {
		t.Error("r0 was already up to date")
	}
	wantStored(t, r[2], "k", quorum.Versioned{Value: "new", Version: 2})
}

func TestAMissingKeyIsNotFoundAndNeedsNoRepair(t *testing.T) {
	store, _ := cluster(t, 2, 2)
	if value, found, err := store.Get("nothing"); err != nil || found || value != "" {
		t.Errorf("Get = %q, %v, %v; want nothing", value, found, err)
	}
	if store.ReadRepairs() != 0 {
		t.Errorf("ReadRepairs() = %d, want 0", store.ReadRepairs())
	}
}

func TestAReadFailsWithoutRAnswers(t *testing.T) {
	store, r := cluster(t, 1, 2)
	wantPut(t, store, "k", "v", 1)
	r[0].Down, r[1].Down = true, true
	if _, found, err := store.Get("k"); found || !errors.Is(err, quorum.ErrQuorumNotReached) {
		t.Errorf("Get with one replica up returned %v, want ErrQuorumNotReached", err)
	}
}

func TestImpossibleQuorumsAreRefused(t *testing.T) {
	if _, err := quorum.NewStore(nil, 1, 1); err == nil {
		t.Error("a store needs replicas")
	}
	_, replicas := cluster(t, 1, 1)
	for _, q := range [][2]int{{0, 1}, {4, 1}, {1, 0}, {1, 4}} {
		if _, err := quorum.NewStore(replicas, q[0], q[1]); err == nil {
			t.Errorf("W, R = %v should be refused", q)
		}
	}
}
