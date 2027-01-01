using Xunit;

namespace Dojo.Tests;

public class ShardedClientTests
{
    [Fact]
    public void A_value_written_can_be_read_back()
    {
        var shards = new Dictionary<string, IShard> { ["a"] = new MemoryShard(), ["b"] = new MemoryShard(), ["c"] = new MemoryShard() };
        var client = new ShardedClient(shards, 50, 2, 3);
        Assert.Equal(2, client.Put("user:42", "Ada"));
        Assert.Equal("Ada", client.Get("user:42"));
    }
}
