using Xunit;

namespace Dojo.Tests;

public class RangeToolkitTests
{
    [Fact]
    public void Range_adds() =>
        Assert.Equal([-2, 10, 10, 15, 5, 5], RangeAdds.Apply(6, [new(1, 4, 10), new(3, 6, 5), new(0, 1, -2)]));

    [Fact]
    public void Fenwick_sums_updates_and_search()
    {
        var f = new Fenwick([3, 0, 4, 1, 5]);
        Assert.Equal(13, f.Sum(0, 5));
        Assert.Equal(5, f.Sum(2, 4));
        Assert.Equal(0, f.Sum(3, 3));
        f.Add(1, 2); // 3, 2, 4, 1, 5
        Assert.Equal(9, f.Sum(0, 3));
        Assert.Equal(0, f.FirstReaching(3));
        Assert.Equal(1, f.FirstReaching(4));
        Assert.Equal(4, f.FirstReaching(15));
        Assert.Equal(-1, f.FirstReaching(16));
    }

    [Fact]
    public void Sparse_min_and_max_tree()
    {
        long[] values = [5, 2, 8, 2, 9, 1];
        var sparse = new SparseMin(values);
        Assert.Equal(2, sparse.Min(0, 4));
        Assert.Equal(1, sparse.Min(2, 6));
        var tree = new MaxTree(values);
        Assert.Equal(9, tree.Max(0, 6));
        Assert.Equal(2, tree.ArgMax(0, 4));
        tree[0] = 9;
        Assert.Equal(0, tree.ArgMax(0, 6)); // ties go to the first position
    }
}
