import time
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from cache_stats import CacheStats
from fake_clock import FakeClock
from lru_ttl_cache import LruTtlCache

SECOND = timedelta(seconds=1)


@pytest.fixture
def clock() -> FakeClock:
    return FakeClock()


def cache_of(capacity: int, clock: FakeClock) -> LruTtlCache[str, int]:
    return LruTtlCache(capacity, 60 * SECOND, clock)


def test_reads_count_hits_and_misses(clock):
    cache = cache_of(10, clock)
    cache.put("a", 1)
    cache.get("a")
    cache.get("a")
    cache.get("missing")
    assert cache.stats() == CacheStats(2, 1, 0, 0)


def test_a_read_makes_an_entry_recent(clock):
    cache = cache_of(3, clock)
    for value, key in enumerate("abc", start=1):
        cache.put(key, value)
    cache.get("a")
    cache.put("d", 4)
    assert cache.get("b") is None, "b was the least recently used"
    assert cache.get("a") == 1
    assert cache.stats().evictions == 1


def test_overwriting_a_key_refreshes_it_and_evicts_nothing(clock):
    cache = cache_of(2, clock)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 10)
    assert cache.stats().evictions == 0
    cache.put("c", 3)
    assert cache.get("b") is None
    assert cache.get("a") == 10
    assert cache.size() == 2


def test_an_entry_expires_exactly_at_its_ttl(clock):
    cache = cache_of(10, clock)
    cache.put("a", 1)
    clock.advance(seconds=59, milliseconds=999)
    assert cache.get("a") == 1
    clock.advance(milliseconds=1)
    assert cache.get("a") is None
    assert cache.stats() == CacheStats(1, 1, 0, 1)


def test_entries_can_have_their_own_ttl(clock):
    cache = cache_of(10, clock)
    cache.put("short", 1, 5 * SECOND)
    cache.put("long", 2)
    clock.advance(seconds=5)
    assert cache.get("short") is None
    assert cache.get("long") == 2
    cache.put("long", 3, SECOND)
    clock.advance(seconds=1)
    assert cache.get("long") is None, "overwriting replaces the expiry too"


def test_a_full_cache_drops_expired_entries_before_live_ones(clock):
    cache = cache_of(3, clock)
    cache.put("old", 1, SECOND)
    cache.put("b", 2)
    cache.put("c", 3)
    clock.advance(seconds=2)
    cache.get("b")
    cache.get("c")
    cache.put("d", 4)
    assert cache.stats().evictions == 0, "the expired entry made room"
    assert cache.stats().expirations == 1
    assert cache.size() == 3
    assert [cache.get(key) for key in "bcd"] == [2, 3, 4]


def test_size_counts_only_live_entries(clock):
    cache = cache_of(10, clock)
    cache.put("a", 1, SECOND)
    cache.put("b", 2)
    assert cache.size() == 2
    clock.advance(seconds=1)
    assert cache.size() == 1
    assert cache.stats().expirations == 1


def test_get_or_load_loads_a_missing_key_once_and_caches_it(clock):
    cache = cache_of(10, clock)
    asked = []
    assert cache.get_or_load("answer", lambda key: asked.append(key) or 42) == 42
    assert cache.get_or_load("answer", lambda key: asked.append(key) or 0) == 42
    assert asked == ["answer"], "the loader gets the key, once"
    assert cache.stats() == CacheStats(1, 1, 0, 0)
    clock.advance(seconds=60)
    assert cache.get_or_load("answer", lambda _: 7) == 7, "an expired entry is loaded again"


def test_concurrent_misses_on_one_key_cause_a_single_load(clock):
    cache = cache_of(10, clock)
    loads = []
    start = Barrier(16)

    def load(key: str) -> int:
        loads.append(key)
        time.sleep(0.02)
        return 1

    def ask() -> int:
        start.wait()
        return cache.get_or_load("hot", load)

    with ThreadPoolExecutor(16) as pool:
        answers = [future.result() for future in [pool.submit(ask) for _ in range(16)]]
    assert answers == [1] * 16
    assert len(loads) == 1, "the loader ran more than once for the same key"
    assert cache.stats().hits == 15


def test_invalidate_removes_a_key(clock):
    cache = cache_of(10, clock)
    cache.put("a", 1)
    assert cache.invalidate("a") is True
    assert cache.invalidate("a") is False
    assert cache.get("a") is None
    cache.put("b", 2, SECOND)
    clock.advance(seconds=1)
    assert cache.invalidate("b") is False, "an expired entry was not live"


def test_impossible_caches_are_refused(clock):
    with pytest.raises(ValueError):
        LruTtlCache(0, SECOND, clock)
    with pytest.raises(ValueError):
        LruTtlCache(1, timedelta(0), clock)
    with pytest.raises(ValueError):
        cache_of(1, clock).put("a", 1, -SECOND)
