using Xunit;

namespace Dojo.Tests;

public class BloomFilterTests
{
    [Fact]
    public void An_added_item_is_always_found()
    {
        var filter = new BloomFilter(1024, 3);
        filter.Add("user:42");
        Assert.True(filter.MightContain("user:42"));
    }

    [Fact]
    public void An_empty_filter_contains_nothing()
    {
        Assert.False(new BloomFilter(1024, 3).MightContain("user:42"));
    }
}
