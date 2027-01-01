using Xunit;

namespace Dojo.Tests;

public class PartitionMapGradingTests
{
    private static PartitionMap ClusterOf(int partitions, params string[] nodes)
    {
        var cluster = new PartitionMap(partitions);
        foreach (var node in nodes)
        {
            cluster.AddNode(node);
        }
        return cluster;
    }

    private static void AssertBalanced(PartitionMap cluster, int partitions)
    {
        var assignment = cluster.Assignment();
        Assert.Equal(Enumerable.Range(0, partitions), assignment.Values.SelectMany(parts => parts).Order());
        foreach (var (node, parts) in assignment)
        {
            Assert.Equal(parts.Order(), parts);
            Assert.All(parts, partition => Assert.Equal(node, cluster.OwnerOf(partition)));
        }
        var sizes = assignment.Values.Select(parts => parts.Count).ToList();
        Assert.True(sizes.Max() - sizes.Min() <= 1, $"unbalanced: {string.Join(", ", sizes)}");
    }

    [Fact]
    public void The_worked_example_of_the_statement()
    {
        var cluster = new PartitionMap(6);
        Assert.Empty(cluster.AddNode("n1"));
        Assert.Equal([new Move(5, "n1", "n2"), new Move(4, "n1", "n2"), new Move(3, "n1", "n2")], cluster.AddNode("n2"));
        Assert.Equal([new Move(2, "n1", "n3"), new Move(5, "n2", "n3")], cluster.AddNode("n3"));
        var assignment = cluster.Assignment();
        Assert.Equal(["n1", "n2", "n3"], assignment.Keys);
        Assert.Equal([0, 1], assignment["n1"]);
        Assert.Equal([3, 4], assignment["n2"]);
        Assert.Equal([2, 5], assignment["n3"]);
        Assert.Equal([new Move(3, "n2", "n1"), new Move(4, "n2", "n3")], cluster.RemoveNode("n2"));
        Assert.Equal(["n1", "n3"], cluster.Assignment().Keys);
        Assert.Equal([0, 1], assignment["n1"]);
    }

    [Fact]
    public void Adding_a_node_moves_partitions_only_to_it_and_as_few_as_needed()
    {
        var cluster = new PartitionMap(256);
        for (var n = 1; n <= 9; n++)
        {
            var node = $"node-{n}";
            var moves = cluster.AddNode(node);
            Assert.Equal(n == 1 ? 0 : 256 / n, moves.Count);
            Assert.All(moves, move => Assert.True(move.To == node && move.From != node));
            AssertBalanced(cluster, 256);
        }
    }

    [Fact]
    public void Removing_a_node_moves_only_its_partitions()
    {
        var cluster = ClusterOf(64, "n1", "n2", "n3", "n4", "n5");
        var before = cluster.Assignment();
        var moves = cluster.RemoveNode("n3");
        Assert.Equal(before["n3"], moves.Select(move => move.Partition));
        Assert.All(moves, move => Assert.Equal("n3", move.From));
        var after = cluster.Assignment();
        foreach (var node in new[] { "n1", "n2", "n4", "n5" })
        {
            Assert.Subset(after[node].ToHashSet(), before[node].ToHashSet());
        }
        AssertBalanced(cluster, 64);
    }

    [Fact]
    public void Keys_keep_their_partition_and_move_only_with_it()
    {
        var cluster = ClusterOf(32, "a", "b");
        var before = Enumerable.Range(0, 2000).ToDictionary(i => $"user-{i}", i => cluster.NodeFor($"user-{i}"));
        var moved = cluster.AddNode("c").Select(move => move.Partition).ToHashSet();
        foreach (var (key, node) in before)
        {
            var partition = (int)(Hashing.Hash64(key) % 32);
            Assert.Equal(partition, cluster.PartitionFor(key));
            Assert.Equal(moved.Contains(partition), cluster.NodeFor(key) != node);
        }
    }

    [Fact]
    public void Any_sequence_of_joins_and_leaves_stays_balanced()
    {
        var random = new Random(7);
        var cluster = new PartitionMap(100);
        var nodes = new List<string>();
        for (var step = 0; step < 200; step++)
        {
            if (nodes.Count < 2 || (nodes.Count < 12 && random.Next(2) == 0))
            {
                nodes.Add($"n{step}");
                cluster.AddNode($"n{step}");
            }
            else
            {
                var leaving = nodes[random.Next(nodes.Count)];
                nodes.Remove(leaving);
                cluster.RemoveNode(leaving);
            }
            AssertBalanced(cluster, 100);
        }
    }

    [Fact]
    public void More_nodes_than_partitions_leave_some_nodes_empty()
    {
        var cluster = ClusterOf(2, "a", "b");
        Assert.Empty(cluster.AddNode("c"));
        Assert.Empty(cluster.Assignment()["c"]);
        AssertBalanced(cluster, 2);
        Assert.Empty(cluster.RemoveNode("c"));
    }

    [Fact]
    public void Invalid_operations_are_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => new PartitionMap(0));
        var cluster = new PartitionMap(8);
        Assert.Throws<InvalidOperationException>(() => cluster.OwnerOf(0));
        cluster.AddNode("a");
        Assert.ThrowsAny<ArgumentException>(() => cluster.AddNode("a"));
        Assert.ThrowsAny<ArgumentException>(() => cluster.RemoveNode("ghost"));
        Assert.ThrowsAny<ArgumentException>(() => cluster.OwnerOf(8));
        Assert.ThrowsAny<ArgumentException>(() => cluster.OwnerOf(-1));
        Assert.Throws<InvalidOperationException>(() => cluster.RemoveNode("a"));
    }
}
