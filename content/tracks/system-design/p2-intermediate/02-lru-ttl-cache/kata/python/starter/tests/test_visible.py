from datetime import timedelta

from fake_clock import FakeClock
from lru_ttl_cache import LruTtlCache


def test_a_value_put_can_be_read():
    cache = LruTtlCache(10, timedelta(minutes=5), FakeClock())
    cache.put("user:1", "Ada")
    assert cache.get("user:1") == "Ada"


def test_the_least_recently_used_entry_is_evicted():
    cache = LruTtlCache(2, timedelta(minutes=5), FakeClock())
    for key in "abc":
        cache.put(key, key)
    assert cache.get("a") is None
