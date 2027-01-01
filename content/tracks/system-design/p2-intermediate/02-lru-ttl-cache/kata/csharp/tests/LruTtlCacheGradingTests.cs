using Xunit;

namespace Dojo.Tests;

public class LruTtlCacheGradingTests
{
    private static readonly TimeSpan Second = TimeSpan.FromSeconds(1);
    private readonly FakeClock clock = new();

    private LruTtlCache<string, int> CacheOf(int capacity) => new(capacity, 60 * Second, clock);

    private static int? Read(LruTtlCache<string, int> cache, string key) => cache.TryGet(key, out var value) ? value : null;

    [Fact]
    public void Reads_count_hits_and_misses()
    {
        var cache = CacheOf(10);
        cache.Put("a", 1);
        Read(cache, "a");
        Read(cache, "a");
        Read(cache, "missing");
        Assert.Equal(new CacheStats(2, 1, 0, 0), cache.Stats);
    }

    [Fact]
    public void A_read_makes_an_entry_recent()
    {
        var cache = CacheOf(3);
        cache.Put("a", 1);
        cache.Put("b", 2);
        cache.Put("c", 3);
        Read(cache, "a");
        cache.Put("d", 4);
        Assert.Null(Read(cache, "b"));
        Assert.Equal(1, Read(cache, "a"));
        Assert.Equal(1, cache.Stats.Evictions);
    }

    [Fact]
    public void Overwriting_a_key_refreshes_it_and_evicts_nothing()
    {
        var cache = CacheOf(2);
        cache.Put("a", 1);
        cache.Put("b", 2);
        cache.Put("a", 10);
        Assert.Equal(0, cache.Stats.Evictions);
        cache.Put("c", 3);
        Assert.Null(Read(cache, "b"));
        Assert.Equal(10, Read(cache, "a"));
        Assert.Equal(2, cache.Count);
    }

    [Fact]
    public void An_entry_expires_exactly_at_its_ttl()
    {
        var cache = CacheOf(10);
        cache.Put("a", 1);
        clock.Advance(TimeSpan.FromMilliseconds(59_999));
        Assert.Equal(1, Read(cache, "a"));
        clock.Advance(TimeSpan.FromMilliseconds(1));
        Assert.Null(Read(cache, "a"));
        Assert.Equal(new CacheStats(1, 1, 0, 1), cache.Stats);
    }

    [Fact]
    public void Entries_can_have_their_own_ttl()
    {
        var cache = CacheOf(10);
        cache.Put("short", 1, 5 * Second);
        cache.Put("long", 2);
        clock.Advance(5 * Second);
        Assert.Null(Read(cache, "short"));
        Assert.Equal(2, Read(cache, "long"));
        cache.Put("long", 3, Second);
        clock.Advance(Second);
        Assert.Null(Read(cache, "long"));
    }

    [Fact]
    public void A_full_cache_drops_expired_entries_before_live_ones()
    {
        var cache = CacheOf(3);
        cache.Put("old", 1, Second);
        cache.Put("b", 2);
        cache.Put("c", 3);
        clock.Advance(2 * Second);
        Read(cache, "b");
        Read(cache, "c");
        cache.Put("d", 4);
        Assert.Equal((0, 1), (cache.Stats.Evictions, cache.Stats.Expirations));
        Assert.Equal(3, cache.Count);
        Assert.Equal([2, 3, 4], new[] { "b", "c", "d" }.Select(key => Read(cache, key)));
    }

    [Fact]
    public void Count_is_only_live_entries()
    {
        var cache = CacheOf(10);
        cache.Put("a", 1, Second);
        cache.Put("b", 2);
        Assert.Equal(2, cache.Count);
        clock.Advance(Second);
        Assert.Equal(1, cache.Count);
        Assert.Equal(1, cache.Stats.Expirations);
    }

    [Fact]
    public void GetOrLoad_loads_a_missing_key_once_and_caches_it()
    {
        var cache = CacheOf(10);
        var asked = new List<string>();
        int Load(string key)
        {
            asked.Add(key);
            return 42;
        }
        Assert.Equal(42, cache.GetOrLoad("answer", Load));
        Assert.Equal(42, cache.GetOrLoad("answer", Load));
        Assert.Equal(["answer"], asked);
        Assert.Equal(new CacheStats(1, 1, 0, 0), cache.Stats);
        clock.Advance(60 * Second);
        Assert.Equal(7, cache.GetOrLoad("answer", _ => 7));
    }

    [Fact]
    public void Concurrent_misses_on_one_key_cause_a_single_load()
    {
        var cache = CacheOf(10);
        var loads = 0;
        using var start = new Barrier(16);
        var threads = Enumerable.Range(0, 16).Select(_ => new Thread(() =>
        {
            start.SignalAndWait();
            cache.GetOrLoad("hot", _ =>
            {
                Interlocked.Increment(ref loads);
                Thread.Sleep(20);
                return 1;
            });
        })).ToList();
        threads.ForEach(thread => thread.Start());
        threads.ForEach(thread => thread.Join());
        Assert.True(loads == 1, "the loader ran more than once for the same key");
        Assert.Equal(15, cache.Stats.Hits);
    }

    [Fact]
    public void Invalidate_removes_a_key()
    {
        var cache = CacheOf(10);
        cache.Put("a", 1);
        Assert.True(cache.Invalidate("a"));
        Assert.False(cache.Invalidate("a"));
        Assert.Null(Read(cache, "a"));
        cache.Put("b", 2, Second);
        clock.Advance(Second);
        Assert.False(cache.Invalidate("b"), "an expired entry was not live");
    }

    [Fact]
    public void Impossible_caches_are_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => new LruTtlCache<string, int>(0, Second, clock));
        Assert.ThrowsAny<ArgumentException>(() => new LruTtlCache<string, int>(1, TimeSpan.Zero, clock));
        Assert.ThrowsAny<ArgumentException>(() => CacheOf(1).Put("a", 1, -Second));
    }
}
