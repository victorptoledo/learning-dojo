package replicated_test

import (
	"errors"
	"fmt"
	"testing"

	"dojo/replicated"
)

type (
	node    = replicated.Node
	session = replicated.Session
)

// world is a store whose helpers stop the test when a call returns an unexpected error.
type world struct {
	*replicated.Store
	t *testing.T
}

func nodes(names ...string) []*node {
	var list []*node
	for _, name := range names {
		list = append(list, replicated.NewNode(name))
	}
	return list
}

func newWorld(t *testing.T, partitions ...[]*node) world {
	t.Helper()
	store, err := replicated.NewStore(partitions)
	if err != nil {
		t.Fatalf("NewStore failed: %v", err)
	}
	return world{store, t}
}

func (w world) put(s *session, key, value string, want int) {
	w.t.Helper()
	if got, err := w.Put(s, key, value); err != nil || got != want {
		w.t.Fatalf("Put(%q, %q) = %d, %v; want position %d", key, value, got, err, want)
	}
}

func (w world) wantGet(s *session, key, want string) {
	w.t.Helper()
	if got, found, err := w.Get(s, key); err != nil || !found || got != want {
		w.t.Fatalf("Get(%q) = %q, %v, %v; want %q", key, got, found, err, want)
	}
}

func (w world) wantGetError(s *session, key string, want error) {
	w.t.Helper()
	if value, _, err := w.Get(s, key); !errors.Is(err, want) {
		w.t.Errorf("Get(%q) = %q, %v; want the error %q", key, value, err, want)
	}
}

func (w world) wantPutError(s *session, key string, want error) {
	w.t.Helper()
	if _, err := w.Put(s, key, "x"); !errors.Is(err, want) {
		w.t.Errorf("Put(%q) returned %v; want the error %q", key, err, want)
	}
}

func (w world) replicate(limit, want int) {
	w.t.Helper()
	if got, err := w.Replicate(limit); err != nil || got != want {
		w.t.Fatalf("Replicate(%d) = %d, %v; want %d entries", limit, got, err, want)
	}
}

func (w world) wantLag(node string, want int) {
	w.t.Helper()
	if got, err := w.Lag(node); err != nil || got != want {
		w.t.Errorf("Lag(%q) = %d, %v; want %d", node, got, err, want)
	}
}

func (w world) wantLeader(partition int, leader string, epoch int) {
	w.t.Helper()
	gotLeader, err1 := w.LeaderOf(partition)
	gotEpoch, err2 := w.EpochOf(partition)
	if err1 != nil || err2 != nil || gotLeader != leader || gotEpoch != epoch {
		w.t.Errorf("partition %d: leader %q, epoch %d; want %q, %d", partition, gotLeader, gotEpoch, leader, epoch)
	}
}

func (w world) failover(partition int, from, to string, epoch, lost int) {
	w.t.Helper()
	want := replicated.Failover{Partition: partition, OldLeader: from, NewLeader: to, Epoch: epoch, LostWrites: lost}
	if got, err := w.Failover(partition); err != nil || got != want {
		w.t.Fatalf("Failover(%d) = %+v, %v; want %+v", partition, got, err, want)
	}
}

func wantReads(t *testing.T, group []*node, want ...int) {
	t.Helper()
	for i, n := range group {
		if n.Reads != want[i] {
			t.Errorf("%s served %d reads, want %d", n.Name, n.Reads, want[i])
		}
	}
}

func TestNewStoreRejectsEmptyAndRepeatedNodes(t *testing.T) {
	for _, partitions := range [][][]*node{nil, {nodes("a"), nil}, {nodes("a", "b"), nodes("c", "a")}} {
		if _, err := replicated.NewStore(partitions); err == nil {
			t.Errorf("a store with %d partitions was accepted", len(partitions))
		}
	}
}

func TestKeysGoToTheLeaderOfTheirPartition(t *testing.T) {
	partitions := [][]*node{nodes("a1", "a2"), nodes("b1", "b2"), nodes("c1", "c2")}
	w := newWorld(t, partitions...)
	s := replicated.NewSession()
	var expected [3]int
	for i := range 60 {
		key := fmt.Sprintf("user:%d", i)
		partition := w.PartitionFor(key)
		if want := int(replicated.Hash64(key) % 3); partition != want {
			t.Fatalf("PartitionFor(%q) = %d, want %d", key, partition, want)
		}
		expected[partition]++
		w.put(s, key, "v", expected[partition])
	}
	for i, group := range partitions {
		if group[0].Position() != expected[i] || group[1].Position() != 0 {
			t.Errorf("partition %d: positions %d and %d", i, group[0].Position(), group[1].Position())
		}
	}
	w.wantLeader(1, "b1", 1)
	for _, partition := range []int{3, -1} {
		if _, err := w.LeaderOf(partition); err == nil {
			t.Errorf("LeaderOf(%d) should return an error", partition)
		}
		if _, err := w.EpochOf(partition); err == nil {
			t.Errorf("EpochOf(%d) should return an error", partition)
		}
	}
}

func TestReplicateShipsEntriesInOrderUpToTheLimit(t *testing.T) {
	group := nodes("a", "b", "c")
	w := newWorld(t, group)
	s := replicated.NewSession()
	for i := 1; i <= 5; i++ {
		w.put(s, fmt.Sprintf("k%d", i), fmt.Sprintf("v%d", i), i)
	}
	w.wantLag("b", 5)
	w.wantLag("a", 0) // the leader is never behind itself
	if _, err := w.Replicate(0); err == nil {
		t.Error("Replicate(0) should return an error")
	}
	if _, err := w.Lag("zed"); err == nil {
		t.Error("Lag of an unknown node should return an error")
	}
	w.replicate(2, 4)
	w.wantLag("b", 3)
	w.wantLag("c", 3)
	group[2].Down = true
	w.replicate(10, 3) // a follower that is down is skipped
	w.wantLag("b", 0)
	group[2].Down = false
	w.replicate(10, 3)
	w.replicate(10, 0)
	if value, _, _ := group[2].Get("k5"); value != "v5" {
		t.Errorf("c has k5 = %q, want v5", value)
	}
}

func TestReadYourWritesPicksTheFirstFollowerThatHasTheWrite(t *testing.T) {
	group := nodes("a", "b", "c")
	w := newWorld(t, group)
	ada := replicated.NewSession()
	w.put(ada, "k", "old", 1)
	w.replicate(10, 2)
	w.put(ada, "k", "new", 2)
	group[1].Down = true
	w.replicate(10, 1) // only c has "new"
	group[1].Down = false
	w.wantGet(ada, "k", "new")
	wantReads(t, group, 0, 0, 1)
	w.wantGet(replicated.NewSession(), "k", "old") // a fresh session takes the first follower, b
	wantReads(t, group, 0, 1, 1)
	w.put(ada, "k", "newest", 3)
	w.wantGet(ada, "k", "newest") // nobody has it yet: the leader answers
	wantReads(t, group, 1, 1, 1)
}

func TestMonotonicReadsNeverGoBackInTime(t *testing.T) {
	group := nodes("a", "b", "c")
	b, c := group[1], group[2]
	w := newWorld(t, group)
	writer, reader := replicated.NewSession(), replicated.NewSession()
	w.put(writer, "comment", "first", 1)
	w.replicate(10, 2)
	w.put(writer, "comment", "edited", 2)
	b.Down = true
	w.replicate(10, 1) // b at 1, c at 2
	b.Down, c.Down = false, true
	w.wantGet(reader, "comment", "first") // b is the only follower up
	c.Down = false
	w.wantGet(reader, "comment", "first")
	b.Down = true
	w.wantGet(reader, "comment", "edited") // c is ahead: the reader moves forward
	b.Down = false
	w.wantGet(reader, "comment", "edited")
	wantReads(t, group, 0, 2, 2) // the reader is not sent back to b
	if token, found := reader.Token(0); !found || token != (replicated.Token{Epoch: 1, Position: 2}) {
		t.Errorf("token = %+v, %v; want epoch 1, position 2", token, found)
	}
}

func TestFollowersKeepServingReadsWhileTheLeaderIsDown(t *testing.T) {
	group := nodes("a", "b")
	w := newWorld(t, group)
	old, fresh := replicated.NewSession(), replicated.NewSession()
	w.put(old, "k", "1", 1)
	w.replicate(10, 1)
	w.put(fresh, "k", "2", 2)
	group[0].Down = true
	w.wantGet(old, "k", "1") // b has everything this session saw
	w.wantGet(replicated.NewSession(), "k", "1")
	w.wantGetError(fresh, "k", replicated.ErrLeaderUnavailable) // only the leader had write 2
	w.wantPutError(old, "k", replicated.ErrLeaderUnavailable)
	w.replicate(10, 0)
}

func TestFailoverNeedsADeadLeaderAndALiveFollower(t *testing.T) {
	group := nodes("a", "b", "c")
	w := newWorld(t, group)
	if _, err := w.Failover(0); err == nil {
		t.Error("the leader is up: Failover should return an error")
	}
	if _, err := w.Failover(1); err == nil {
		t.Error("there is no partition 1")
	}
	for _, n := range group {
		n.Down = true
	}
	if _, err := w.Failover(0); !errors.Is(err, replicated.ErrLeaderUnavailable) {
		t.Errorf("Failover without followers returned %v", err)
	}
	w.wantLeader(0, "a", 1) // a failed failover changes nothing
}

func TestFailoverTakesTheMostAdvancedFollowerTiesByListOrder(t *testing.T) {
	group := nodes("a", "b", "c", "d")
	w := newWorld(t, group)
	s := replicated.NewSession()
	w.put(s, "k", "1", 1)
	w.replicate(10, 3)
	w.put(s, "k", "2", 2)
	group[1].Down = true
	w.replicate(10, 2) // c and d at 2, b at 1
	group[1].Down, group[0].Down = false, true
	w.failover(0, "a", "c", 2, 0) // c and d tie at 2: c comes first
	w.wantGet(s, "k", "2")
	w.put(s, "k", "3", 3) // the new leader continues the log
	if token, _ := s.Token(0); token != (replicated.Token{Epoch: 2, Position: 3}) {
		t.Errorf("token = %+v; want epoch 2, position 3", token)
	}
	if entries, err := group[2].EntriesAfter(2, 1); err != nil || entries[0].Epoch != 2 {
		t.Errorf("entries = %v, %v; new writes carry the new epoch", entries, err)
	}
	w.replicate(10, 3) // b gets 2 entries and d one; a is down
}

func TestASessionWhoseWritesSurvivedKeepsItsGuarantees(t *testing.T) {
	group := nodes("a", "b", "c")
	w := newWorld(t, group)
	kept, lost := replicated.NewSession(), replicated.NewSession()
	w.put(kept, "k", "kept", 1)
	w.replicate(10, 2)
	w.put(lost, "k", "lost", 2)
	group[0].Down = true
	w.failover(0, "a", "b", 2, 1)
	w.wantGet(kept, "k", "kept")
	w.put(kept, "k", "after", 2)
	w.wantGet(kept, "k", "after")
	for range 2 { // every call fails: the client must start a new session
		w.wantGetError(lost, "k", replicated.ErrLostWrite)
		w.wantPutError(lost, "k", replicated.ErrLostWrite)
	}
}

func TestPartitionsFailOverIndependently(t *testing.T) {
	a := nodes("a1", "a2")
	w := newWorld(t, a, nodes("b1", "b2"))
	s := replicated.NewSession()
	keys := map[int]string{}
	for i := 0; len(keys) < 2 && i < 1000; i++ {
		key := fmt.Sprintf("key-%d", i)
		keys[w.PartitionFor(key)] = key
	}
	w.put(s, keys[0], "a", 1)
	w.put(s, keys[1], "b", 1) // neither is replicated
	a[0].Down = true
	w.failover(0, "a1", "a2", 2, 1)
	w.wantGetError(s, keys[0], replicated.ErrLostWrite)
	w.wantGet(s, keys[1], "b")
	w.wantLeader(1, "b1", 1)
}

func TestAnOldLeaderComesBackWithoutItsLostWrites(t *testing.T) {
	group := nodes("a", "b")
	a := group[0]
	w := newWorld(t, group)
	s := replicated.NewSession()
	w.put(s, "k", "1", 1)
	w.replicate(10, 1)
	w.put(s, "k", "lost-2", 2)
	w.put(s, "k", "lost-3", 3)
	w.put(s, "other", "lost-4", 4)
	a.Down = true
	w.failover(0, "a", "b", 2, 3)
	a.Down = false

	fresh := replicated.NewSession()
	w.wantGet(fresh, "k", "1")
	wantReads(t, group, 0, 1) // a still holds lost writes: it must not answer
	w.put(fresh, "k", "2", 2)
	w.replicate(10, 1) // a is cut back to position 1 and then gets the new write
	if w.TruncatedEntries() != 3 {
		t.Errorf("TruncatedEntries() = %d, want 3", w.TruncatedEntries())
	}
	if value, _, _ := a.Get("k"); value != "2" || a.Position() != 2 {
		t.Errorf("a is at %d with k = %q; want 2 and \"2\"", a.Position(), value)
	}
	if _, found, _ := a.Get("other"); found {
		t.Error("the lost key should be gone too")
	}
	w.wantLag("a", 0)
}

func TestOnlyWritesThatEveryLaterLeaderHadSurviveAChainOfFailovers(t *testing.T) {
	group := nodes("a", "b", "c", "d")
	a, b, c, d := group[0], group[1], group[2], group[3]
	w := newWorld(t, group)
	sessions := make([]*session, 7) // the session that wrote v1 is at index 1
	for i := range sessions {
		sessions[i] = replicated.NewSession()
	}
	for i := 1; i <= 5; i++ {
		w.put(sessions[i], "k", fmt.Sprintf("v%d", i), i)
	}
	w.replicate(3, 9) // b, c, d at 3
	c.Down, d.Down = true, true
	w.replicate(10, 2) // b at 5
	a.Down = true
	w.failover(0, "a", "b", 2, 0)
	w.put(sessions[6], "k", "v6", 6)
	b.Down, c.Down = true, false
	w.failover(0, "b", "c", 3, 3) // c only had 3 of b's 6 entries

	w.wantGet(sessions[3], "k", "v3")                         // in every later leader's log
	w.wantGetError(sessions[4], "k", replicated.ErrLostWrite) // survived epoch 2 but not epoch 3
	w.wantGetError(sessions[6], "k", replicated.ErrLostWrite)
	a.Down, b.Down, d.Down = false, false, false
	w.put(replicated.NewSession(), "k", "v7", 4)
	w.replicate(10, 3)
	if w.TruncatedEntries() != 2+3 {
		t.Errorf("TruncatedEntries() = %d; a drops 4 and 5, b drops 4, 5 and 6", w.TruncatedEntries())
	}
	for _, n := range []*node{a, b, d} {
		if value, _, _ := n.Get("k"); value != "v7" || n.Position() != 4 {
			t.Errorf("%s is at %d with k = %q; want 4 and v7", n.Name, n.Position(), value)
		}
	}
}

func TestTwoStoresShareNothing(t *testing.T) {
	group := nodes("a", "b")
	first, second := newWorld(t, group), newWorld(t, nodes("a", "b"))
	first.put(replicated.NewSession(), "k", "1", 1)
	group[0].Down = true
	first.failover(0, "a", "b", 2, 1)
	group[0].Down = false
	first.replicate(10, 0)
	first.wantLeader(0, "b", 2)
	second.wantLeader(0, "a", 1)
	if first.TruncatedEntries() != 1 || second.TruncatedEntries() != 0 {
		t.Errorf("truncated %d and %d, want 1 and 0", first.TruncatedEntries(), second.TruncatedEntries())
	}
}
