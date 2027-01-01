package lru_test

import (
	"testing"
	"time"

	"dojo/lru"
)

func newCache(t *testing.T, capacity int, clock *fakeClock) *lru.Cache[string, int] {
	t.Helper()
	cache, err := lru.New[string, int](capacity, time.Minute, clock.now)
	if err != nil {
		t.Fatalf("New(%d) failed: %v", capacity, err)
	}
	return cache
}

func TestAValuePutCanBeRead(t *testing.T) {
	cache := newCache(t, 10, newFakeClock())
	cache.Put("user:1", 36)
	if value, found := cache.Get("user:1"); !found || value != 36 {
		t.Errorf("Get = %d, %v; want 36", value, found)
	}
}

func TestTheLeastRecentlyUsedEntryIsEvicted(t *testing.T) {
	cache := newCache(t, 2, newFakeClock())
	cache.Put("a", 1)
	cache.Put("b", 2)
	cache.Put("c", 3)
	if value, found := cache.Get("a"); found {
		t.Errorf("a should be gone, got %d", value)
	}
}
