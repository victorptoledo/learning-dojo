using Xunit;

namespace Dojo.Tests;

public class HashRingTests
{
    [Fact]
    public void A_single_node_owns_every_key()
    {
        var ring = new HashRing(10);
        ring.Add("cache-a");
        Assert.Equal("cache-a", ring.NodeFor("user:42"));
        Assert.Equal("cache-a", ring.NodeFor("user:43"));
    }

    [Fact]
    public void The_same_key_always_lands_on_the_same_node()
    {
        var ring = new HashRing(50);
        ring.Add("cache-a");
        ring.Add("cache-b");
        ring.Add("cache-c");
        Assert.Equal(ring.NodeFor("session:7"), ring.NodeFor("session:7"));
    }
}
