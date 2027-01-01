using Xunit;

namespace Dojo.Tests;

public class HashRingGradingTests
{
    private static readonly string[] Keys = [.. Enumerable.Range(0, 20_000).Select(i => $"key-{i}")];

    private static HashRing RingOf(int virtualNodes, params string[] nodes)
    {
        var ring = new HashRing(virtualNodes);
        foreach (var node in nodes)
        {
            ring.Add(node);
        }
        return ring;
    }

    private static string[] Owners(HashRing ring) => [.. Keys.Select(ring.NodeFor)];

    /// <summary>The nodes of a ring with one point each, in the order met from the key's point.</summary>
    private static string[] Clockwise(string key, params string[] nodes)
    {
        var h = Hashing.Hash64(key);
        var points = nodes.Select(node => (Hash: Hashing.Hash64(node + "#0"), Node: node)).Order().ToList();
        return [.. points.Where(p => p.Hash >= h).Concat(points.Where(p => p.Hash < h)).Select(p => p.Node)];
    }

    [Fact]
    public void Invalid_rings_and_empty_rings_are_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => new HashRing(0));
        var ring = new HashRing(10);
        Assert.Throws<InvalidOperationException>(() => ring.NodeFor("k"));
        Assert.ThrowsAny<ArgumentException>(() => ring.Add(" "));
        Assert.ThrowsAny<ArgumentException>(() => ring.Add(null));
    }

    [Fact]
    public void With_one_point_per_node_the_owner_is_the_next_point_clockwise()
    {
        var ring = RingOf(1, "a", "b", "c");
        for (var i = 0; i < 200; i++)
        {
            Assert.Equal(Clockwise($"k{i}", "a", "b", "c")[0], ring.NodeFor($"k{i}"));
        }
    }

    [Fact]
    public void The_load_is_spread_evenly_with_virtual_nodes()
    {
        var shares = Owners(RingOf(200, "n1", "n2", "n3", "n4")).CountBy(owner => owner).ToList();
        Assert.Equal(4, shares.Count);
        Assert.All(shares, share => Assert.InRange(share.Value / (double)Keys.Length, 0.18, 0.32));
    }

    [Fact]
    public void Adding_a_node_moves_few_keys_and_only_to_the_new_node()
    {
        var ring = RingOf(200, "n1", "n2", "n3");
        var before = Owners(ring);
        ring.Add("n4");
        var moved = Owners(ring).Where((owner, i) => owner != before[i]).ToList();
        Assert.All(moved, owner => Assert.Equal("n4", owner));
        Assert.InRange(moved.Count / (double)Keys.Length, 0.15, 0.35);
    }

    [Fact]
    public void Removing_a_node_moves_only_its_own_keys()
    {
        var ring = RingOf(200, "n1", "n2", "n3", "n4");
        var before = Owners(ring);
        ring.Remove("n2");
        var after = Owners(ring);
        for (var i = 0; i < Keys.Length; i++)
        {
            Assert.True(before[i] == "n2" ? after[i] != "n2" : after[i] == before[i], $"{Keys[i]}: {before[i]} became {after[i]}");
        }
        Assert.Equal(["n1", "n3", "n4"], ring.Nodes);
    }

    [Fact]
    public void Adding_twice_and_removing_unknown_nodes_change_nothing()
    {
        var ring = RingOf(100, "n2", "n1");
        var before = Owners(ring);
        ring.Add("n1");
        ring.Remove("ghost");
        Assert.Equal(before, Owners(ring));
        if (ring.Nodes is IList<string> { IsReadOnly: false } list)
        {
            list[0] = "x";
        }
        Assert.Equal(["n1", "n2"], ring.Nodes);
        ring.Remove("n1");
        ring.Remove("n2");
        Assert.Throws<InvalidOperationException>(() => ring.NodeFor("k"));
    }

    [Fact]
    public void Replicas_are_the_next_distinct_nodes_clockwise()
    {
        var ring = RingOf(50, "n1", "n2", "n3", "n4", "n5");
        for (var i = 0; i < 500; i++)
        {
            var replicas = ring.NodesFor($"item-{i}", 3);
            Assert.Equal(3, replicas.Count);
            Assert.Equal(3, replicas.Distinct().Count());
            Assert.Equal(ring.NodeFor($"item-{i}"), replicas[0]);
        }
        Assert.Equal(5, ring.NodesFor("x", 9).Count);
        Assert.Empty(ring.NodesFor("x", 0));
        Assert.ThrowsAny<ArgumentException>(() => ring.NodesFor("x", -1));
    }

    [Fact]
    public void Replicas_follow_the_ring_order()
    {
        var ring = RingOf(1, "a", "b", "c", "d");
        for (var i = 0; i < 50; i++)
        {
            Assert.Equal(Clockwise($"key-{i}", "a", "b", "c", "d")[..3], ring.NodesFor($"key-{i}", 3));
        }
    }
}
