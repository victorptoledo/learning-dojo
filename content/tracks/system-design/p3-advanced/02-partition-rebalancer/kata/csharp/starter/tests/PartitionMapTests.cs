using Xunit;

namespace Dojo.Tests;

public class PartitionMapTests
{
    [Fact]
    public void The_first_node_owns_every_partition()
    {
        var cluster = new PartitionMap(4);
        Assert.Empty(cluster.AddNode("n1"));
        Assert.Equal("n1", cluster.OwnerOf(3));
    }

    [Fact]
    public void A_second_node_takes_half_the_partitions()
    {
        var cluster = new PartitionMap(4);
        cluster.AddNode("n1");
        Assert.Equal([new Move(3, "n1", "n2"), new Move(2, "n1", "n2")], cluster.AddNode("n2"));
    }
}
