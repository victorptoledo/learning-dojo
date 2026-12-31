package sharded_test

import (
	"testing"

	"dojo/sharded"
)

// memoryShard is an in-memory shard the tests can break and repair, counting the calls it gets.
type memoryShard struct {
	data              map[string]string
	failing           bool
	refusesPing       bool
	puts, gets, pings int
}

func newMemoryShard() *memoryShard { return &memoryShard{data: map[string]string{}} }

func (s *memoryShard) Put(key, value string) error {
	s.puts++
	if s.failing {
		return sharded.ErrShardUnavailable
	}
	s.data[key] = value
	return nil
}

func (s *memoryShard) Get(key string) (string, bool, error) {
	s.gets++
	if s.failing {
		return "", false, sharded.ErrShardUnavailable
	}
	value, found := s.data[key]
	return value, found, nil
}

func (s *memoryShard) Ping() bool {
	s.pings++
	return !s.refusesPing && !s.failing
}

func TestAValueWrittenCanBeReadBack(t *testing.T) {
	shards := map[string]sharded.Shard{"a": newMemoryShard(), "b": newMemoryShard(), "c": newMemoryShard()}
	client, err := sharded.NewShardedClient(shards, 50, 2, 3)
	if err != nil {
		t.Fatal(err)
	}
	if acks, err := client.Put("user:42", "Ada"); err != nil || acks != 2 {
		t.Errorf("Put = %d, %v; want 2 acknowledgements", acks, err)
	}
	if value, found := client.Get("user:42"); !found || value != "Ada" {
		t.Errorf("Get = %q, %v; want Ada", value, found)
	}
}
