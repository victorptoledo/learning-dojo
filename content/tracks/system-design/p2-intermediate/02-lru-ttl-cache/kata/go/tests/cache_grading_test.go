package lru_test

import (
	"errors"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"dojo/lru"
)

func cacheOf(t *testing.T, capacity int) (*lru.Cache[string, int], *fakeClock) {
	t.Helper()
	clock := newFakeClock()
	cache, err := lru.New[string, int](capacity, time.Minute, clock.now)
	if err != nil {
		t.Fatalf("New(%d) failed: %v", capacity, err)
	}
	return cache, clock
}

func wantValue(t *testing.T, cache *lru.Cache[string, int], key string, want int) {
	t.Helper()
	if got, found := cache.Get(key); !found || got != want {
		t.Errorf("Get(%q) = %d, %v; want %d", key, got, found, want)
	}
}

func wantMissing(t *testing.T, cache *lru.Cache[string, int], key string) {
	t.Helper()
	if got, found := cache.Get(key); found || got != 0 {
		t.Errorf("Get(%q) = %d, %v; want nothing", key, got, found)
	}
}

func wantStats(t *testing.T, cache *lru.Cache[string, int], want lru.Stats) {
	t.Helper()
	if got := cache.Stats(); got != want {
		t.Errorf("Stats() = %+v, want %+v", got, want)
	}
}

func putTTL(t *testing.T, cache *lru.Cache[string, int], key string, value int, ttl time.Duration) {
	t.Helper()
	if err := cache.PutTTL(key, value, ttl); err != nil {
		t.Fatalf("PutTTL(%q) failed: %v", key, err)
	}
}

func TestReadsCountHitsAndMisses(t *testing.T) {
	cache, _ := cacheOf(t, 10)
	cache.Put("a", 1)
	wantValue(t, cache, "a", 1)
	wantValue(t, cache, "a", 1)
	wantMissing(t, cache, "missing")
	wantStats(t, cache, lru.Stats{Hits: 2, Misses: 1})
}

func TestAReadMakesAnEntryRecent(t *testing.T) {
	cache, _ := cacheOf(t, 3)
	cache.Put("a", 1)
	cache.Put("b", 2)
	cache.Put("c", 3)
	wantValue(t, cache, "a", 1)
	cache.Put("d", 4)
	wantMissing(t, cache, "b")
	wantValue(t, cache, "a", 1)
	wantStats(t, cache, lru.Stats{Hits: 2, Misses: 1, Evictions: 1})
}

func TestOverwritingAKeyRefreshesItAndEvictsNothing(t *testing.T) {
	cache, _ := cacheOf(t, 2)
	cache.Put("a", 1)
	cache.Put("b", 2)
	cache.Put("a", 10)
	wantStats(t, cache, lru.Stats{})
	cache.Put("c", 3)
	wantMissing(t, cache, "b")
	wantValue(t, cache, "a", 10)
	if cache.Len() != 2 {
		t.Errorf("Len() = %d, want 2", cache.Len())
	}
}

func TestAnEntryExpiresExactlyAtItsTTL(t *testing.T) {
	cache, clock := cacheOf(t, 10)
	cache.Put("a", 1)
	clock.advance(time.Minute - time.Millisecond)
	wantValue(t, cache, "a", 1)
	clock.advance(time.Millisecond)
	wantMissing(t, cache, "a")
	wantStats(t, cache, lru.Stats{Hits: 1, Misses: 1, Expirations: 1})
}

func TestEntriesCanHaveTheirOwnTTL(t *testing.T) {
	cache, clock := cacheOf(t, 10)
	putTTL(t, cache, "short", 1, 5*time.Second)
	cache.Put("long", 2)
	clock.advance(5 * time.Second)
	wantMissing(t, cache, "short")
	wantValue(t, cache, "long", 2)
	putTTL(t, cache, "long", 3, time.Second)
	clock.advance(time.Second)
	wantMissing(t, cache, "long")
}

func TestAFullCacheDropsExpiredEntriesBeforeLiveOnes(t *testing.T) {
	cache, clock := cacheOf(t, 3)
	putTTL(t, cache, "old", 1, time.Second)
	cache.Put("b", 2)
	cache.Put("c", 3)
	clock.advance(2 * time.Second)
	cache.Put("d", 4)
	wantStats(t, cache, lru.Stats{Expirations: 1})
	wantValue(t, cache, "b", 2)
	wantValue(t, cache, "c", 3)
	wantValue(t, cache, "d", 4)
}

func TestLenCountsOnlyLiveEntries(t *testing.T) {
	cache, clock := cacheOf(t, 10)
	putTTL(t, cache, "a", 1, time.Second)
	cache.Put("b", 2)
	if cache.Len() != 2 {
		t.Errorf("Len() = %d, want 2", cache.Len())
	}
	clock.advance(time.Second)
	if cache.Len() != 1 {
		t.Errorf("Len() = %d, want 1", cache.Len())
	}
	wantStats(t, cache, lru.Stats{Expirations: 1})
}

func TestGetOrLoadLoadsAMissingKeyOnceAndCachesIt(t *testing.T) {
	cache, clock := cacheOf(t, 10)
	var asked []string
	load := func(key string) (int, error) {
		asked = append(asked, key)
		return 42, nil
	}
	for range 2 {
		if value, err := cache.GetOrLoad("answer", load); err != nil || value != 42 {
			t.Errorf("GetOrLoad = %d, %v; want 42", value, err)
		}
	}
	if len(asked) != 1 || asked[0] != "answer" {
		t.Errorf("the loader was called with %v, want answer once", asked)
	}
	wantStats(t, cache, lru.Stats{Hits: 1, Misses: 1})
	clock.advance(time.Minute)
	if value, _ := cache.GetOrLoad("answer", func(string) (int, error) { return 7, nil }); value != 7 {
		t.Errorf("an expired entry is loaded again, got %d", value)
	}
}

func TestALoadThatFailsIsNotCached(t *testing.T) {
	cache, _ := cacheOf(t, 10)
	broken := errors.New("database down")
	if _, err := cache.GetOrLoad("k", func(string) (int, error) { return 9, broken }); !errors.Is(err, broken) {
		t.Errorf("GetOrLoad returned %v, want the loader's error", err)
	}
	if cache.Len() != 0 {
		t.Error("a failed load stores nothing")
	}
}

func TestConcurrentMissesOnOneKeyCauseASingleLoad(t *testing.T) {
	cache, _ := cacheOf(t, 10)
	var loads atomic.Int32
	var callers sync.WaitGroup
	for range 16 {
		callers.Go(func() {
			_, _ = cache.GetOrLoad("hot", func(string) (int, error) {
				loads.Add(1)
				time.Sleep(20 * time.Millisecond)
				return 1, nil
			})
		})
	}
	callers.Wait()
	if loads.Load() != 1 {
		t.Errorf("the loader ran %d times for the same key", loads.Load())
	}
	wantStats(t, cache, lru.Stats{Hits: 15, Misses: 1})
}

func TestInvalidateRemovesAKey(t *testing.T) {
	cache, clock := cacheOf(t, 10)
	cache.Put("a", 1)
	if !cache.Invalidate("a") || cache.Invalidate("a") {
		t.Error("Invalidate is true once, for the live entry")
	}
	wantMissing(t, cache, "a")
	putTTL(t, cache, "b", 2, time.Second)
	clock.advance(time.Second)
	if cache.Invalidate("b") {
		t.Error("an expired entry was not live")
	}
}

func TestImpossibleCachesAreRefused(t *testing.T) {
	if _, err := lru.New[string, int](0, time.Second, time.Now); err == nil {
		t.Error("a capacity of 0 should be refused")
	}
	if _, err := lru.New[string, int](1, 0, time.Now); err == nil {
		t.Error("a TTL of 0 should be refused")
	}
	cache, _ := cacheOf(t, 1)
	if err := cache.PutTTL("a", 1, -time.Second); err == nil {
		t.Error("a negative TTL should be refused")
	}
}
