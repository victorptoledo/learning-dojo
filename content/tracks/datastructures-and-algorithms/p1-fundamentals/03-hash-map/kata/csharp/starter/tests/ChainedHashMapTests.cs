using Xunit;

namespace Dojo.Tests;

public class ChainedHashMapTests
{
    [Fact]
    public void Set_get_and_replace()
    {
        var ages = new ChainedHashMap<string, int>();
        Assert.True(ages.Set("ada", 36), "a new key");
        Assert.False(ages.Set("ada", 37), "a replaced value");
        Assert.True(ages.TryGetValue("ada", out var age));
        Assert.Equal(37, age);
        Assert.Equal(1, ages.Count);
    }

    [Fact]
    public void A_new_map_has_sixteen_buckets() =>
        Assert.Equal(16, new ChainedHashMap<string, string>().BucketCount);
}
