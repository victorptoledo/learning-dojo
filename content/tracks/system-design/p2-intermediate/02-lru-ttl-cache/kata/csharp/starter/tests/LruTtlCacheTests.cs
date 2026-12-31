using Xunit;

namespace Dojo.Tests;

public class LruTtlCacheTests
{
    [Fact]
    public void A_value_put_can_be_read()
    {
        var cache = new LruTtlCache<string, string>(10, TimeSpan.FromMinutes(5), new FakeClock());
        cache.Put("user:1", "Ada");
        Assert.True(cache.TryGet("user:1", out var name));
        Assert.Equal("Ada", name);
    }

    [Fact]
    public void The_least_recently_used_entry_is_evicted()
    {
        var cache = new LruTtlCache<string, int>(2, TimeSpan.FromMinutes(5), new FakeClock());
        cache.Put("a", 1);
        cache.Put("b", 2);
        cache.Put("c", 3);
        Assert.False(cache.TryGet("a", out _));
    }
}
