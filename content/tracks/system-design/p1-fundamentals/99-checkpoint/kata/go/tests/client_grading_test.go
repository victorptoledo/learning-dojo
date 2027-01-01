package sharded_test

import (
	"errors"
	"fmt"
	"slices"
	"testing"

	"dojo/sharded"
)

// fakeShard is the graders' own in-memory shard.
type fakeShard struct {
	data              map[string]string
	failing           bool
	refusesPing       bool
	puts, gets, pings int
}

func (s *fakeShard) Put(key, value string) error {
	s.puts++
	if s.failing {
		return fmt.Errorf("put: %w", sharded.ErrShardUnavailable)
	}
	s.data[key] = value
	return nil
}

func (s *fakeShard) Get(key string) (string, bool, error) {
	s.gets++
	if s.failing {
		return "", false, fmt.Errorf("get: %w", sharded.ErrShardUnavailable)
	}
	value, found := s.data[key]
	return value, found, nil
}

func (s *fakeShard) Ping() bool {
	s.pings++
	return !s.refusesPing && !s.failing
}

func cluster(t *testing.T, replicas, threshold int, names ...string) (*sharded.ShardedClient, map[string]*fakeShard) {
	t.Helper()
	fakes, shards := map[string]*fakeShard{}, map[string]sharded.Shard{}
	for _, name := range names {
		fakes[name] = &fakeShard{data: map[string]string{}}
		shards[name] = fakes[name]
	}
	client, err := sharded.NewShardedClient(shards, 100, replicas, threshold)
	if err != nil {
		t.Fatalf("NewShardedClient failed: %v", err)
	}
	return client, fakes
}

func preference(t *testing.T, key string, replicas int, names ...string) []string {
	t.Helper()
	ring, err := sharded.NewHashRing(100)
	if err != nil {
		t.Fatal(err)
	}
	for _, name := range names {
		ring.Add(name)
	}
	return ring.NodesFor(key, replicas)
}

func mustPut(t *testing.T, client *sharded.ShardedClient, key, value string, acks int) {
	t.Helper()
	if got, err := client.Put(key, value); err != nil || got != acks {
		t.Fatalf("Put(%q) = %d, %v; want %d acknowledgements", key, got, err, acks)
	}
}

func mustFail(t *testing.T, client *sharded.ShardedClient, key string) {
	t.Helper()
	if acks, err := client.Put(key, "x"); !errors.Is(err, sharded.ErrUnavailable) || acks != 0 {
		t.Fatalf("Put(%q) = %d, %v; want ErrUnavailable", key, acks, err)
	}
}

func TestWritesGoToTheReplicasOfThePreferenceList(t *testing.T) {
	client, shards := cluster(t, 2, 3, "a", "b", "c", "d")
	for i := range 50 {
		key := fmt.Sprintf("k%d", i)
		mustPut(t, client, key, "v", 2)
		expected := preference(t, key, 2, "a", "b", "c", "d")
		for name, shard := range shards {
			if _, holds := shard.data[key]; holds != slices.Contains(expected, name) {
				t.Errorf("%s on %s: %v, want replicas %v", key, name, holds, expected)
			}
		}
	}
}

func TestAFailingReplicaIsMarkedDownAfterConsecutiveFailures(t *testing.T) {
	client, shards := cluster(t, 2, 2, "a", "b", "c")
	owner := preference(t, "user:1", 2, "a", "b", "c")[0]
	broken := shards[owner]
	broken.failing = true
	mustPut(t, client, "user:1", "x", 1)
	if !slices.Contains(client.Healthy(), owner) {
		t.Error("one failure is not enough")
	}
	mustPut(t, client, "user:1", "y", 1)
	if slices.Contains(client.Healthy(), owner) {
		t.Error("two consecutive failures mark it down")
	}
	calls := broken.puts
	mustPut(t, client, "user:1", "z", 1)
	if broken.puts != calls {
		t.Error("a shard that is down is not called")
	}
	if value, _ := client.Get("user:1"); value != "z" {
		t.Errorf("Get = %q, want z", value)
	}
}

func TestASuccessResetsTheFailureCount(t *testing.T) {
	client, shards := cluster(t, 1, 2, "a", "b", "c")
	shard := shards[preference(t, "order:9", 1, "a", "b", "c")[0]]
	shard.failing = true
	mustFail(t, client, "order:9")
	shard.failing = false
	mustPut(t, client, "order:9", "2", 1)
	shard.failing = true
	mustFail(t, client, "order:9")
	if got := client.Healthy(); !slices.Equal(got, []string{"a", "b", "c"}) {
		t.Errorf("fail, succeed, fail is not two in a row: healthy = %v", got)
	}
}

func TestReadsFallBackToTheNextReplica(t *testing.T) {
	client, shards := cluster(t, 2, 1, "a", "b", "c")
	mustPut(t, client, "cart:5", "3 items", 2)
	owner := preference(t, "cart:5", 2, "a", "b", "c")[0]
	shards[owner].failing = true
	if value, found := client.Get("cart:5"); !found || value != "3 items" {
		t.Errorf("Get = %q, %v", value, found)
	}
	if slices.Contains(client.Healthy(), owner) {
		t.Errorf("%s should be down", owner)
	}
}

func TestTheBloomFiltersSkipShardsThatNeverSawTheKey(t *testing.T) {
	client, shards := cluster(t, 2, 3, "a", "b", "c")
	if value, found := client.Get("never-written"); found || value != "" {
		t.Errorf("Get = %q, %v; want nothing", value, found)
	}
	if client.SkippedByFilter() != 2 {
		t.Errorf("SkippedByFilter = %d, want 2", client.SkippedByFilter())
	}
	for name, shard := range shards {
		if shard.gets != 0 {
			t.Errorf("%s was asked for a key nobody wrote", name)
		}
	}
	mustPut(t, client, "known", "v", 2)
	if value, _ := client.Get("known"); value != "v" || client.SkippedByFilter() != 2 {
		t.Errorf("Get = %q, SkippedByFilter = %d", value, client.SkippedByFilter())
	}
}

func TestWhenEveryReplicaIsDownWritesFailAndReadsAreEmpty(t *testing.T) {
	client, shards := cluster(t, 2, 1, "a", "b", "c")
	mustPut(t, client, "session:3", "token", 2)
	for _, owner := range preference(t, "session:3", 2, "a", "b", "c") {
		shards[owner].failing = true
	}
	mustFail(t, client, "session:3")
	if _, found := client.Get("session:3"); found {
		t.Error("no replica can answer")
	}
}

func TestProbeBringsBackOnlyShardsThatAnswer(t *testing.T) {
	client, shards := cluster(t, 3, 1, "a", "b", "c")
	for _, shard := range shards {
		shard.failing = true
	}
	mustFail(t, client, "k")
	if got := client.Healthy(); len(got) != 0 {
		t.Errorf("Healthy = %v, want none", got)
	}
	shards["a"].failing = false
	shards["b"].failing = false
	shards["b"].refusesPing = true
	client.Probe()
	if got := client.Healthy(); !slices.Equal(got, []string{"a"}) {
		t.Errorf("Healthy = %v, want [a]", got)
	}
	mustPut(t, client, "k", "v", 1)
	pings := shards["a"].pings
	client.Probe()
	if shards["a"].pings != pings {
		t.Error("healthy shards are not pinged")
	}
}

func TestInvalidClientsAreRefused(t *testing.T) {
	one := map[string]sharded.Shard{"a": &fakeShard{}}
	for _, tc := range []struct {
		shards                            map[string]sharded.Shard
		virtualNodes, replicas, threshold int
	}{{nil, 10, 1, 1}, {one, 0, 1, 1}, {one, 10, 0, 1}, {one, 10, 1, 0}} {
		if _, err := sharded.NewShardedClient(tc.shards, tc.virtualNodes, tc.replicas, tc.threshold); err == nil {
			t.Errorf("a client with %+v should be refused", tc)
		}
	}
}
