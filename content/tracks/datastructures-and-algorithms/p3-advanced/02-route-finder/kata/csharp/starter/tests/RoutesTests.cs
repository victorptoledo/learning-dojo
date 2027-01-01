using Xunit;

namespace Dojo.Tests;

public class RoutesTests
{
    [Fact]
    public void Union_find_merges_sets()
    {
        var sets = new UnionFind(4);
        Assert.True(sets.Union(0, 1));
        Assert.True(sets.Connected(0, 1));
        Assert.Equal(3, sets.Components);
    }

    [Fact]
    public void Small_graphs()
    {
        Assert.Equal(6, Routes.GridDistance(["S.#.", ".##E", "...."]));
        Edge[] edges = [new(0, 1, 4), new(0, 2, 1), new(2, 1, 2), new(1, 3, 1)];
        Assert.Equal([0, 3, 1, 4], Routes.ShortestDistances(4, edges, 0));
        Assert.Equal([0, 2, 1, 3], Routes.ShortestPath(4, edges, 0, 3));
        Assert.Equal(4, Routes.MinimumSpanningTree(4, edges));
    }
}
