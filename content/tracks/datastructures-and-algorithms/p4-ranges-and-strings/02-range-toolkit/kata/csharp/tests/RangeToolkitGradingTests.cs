using Xunit;

namespace Dojo.Tests;

public class RangeToolkitGradingTests
{
    private const double Seconds = 5;

    private static long[] Numbers(Random random, int length, int low, int high) =>
        [.. Enumerable.Range(0, length).Select(_ => (long)random.Next(low, high + 1))];

    private static (int Lo, int Hi) RandomRange(Random random, int n, int least = 0)
    {
        var lo = random.Next(n - least + 1);
        return (lo, random.Next(lo + least, n + 1));
    }

    // ---- correctness against loops ----

    [Fact]
    public void Range_adds_match_a_loop()
    {
        var random = new Random(1);
        for (var round = 0; round < 200; round++)
        {
            var n = random.Next(12);
            var updates = Enumerable.Range(0, random.Next(8)).Select(_ => RandomRange(random, n))
                .Select(range => new Update(range.Lo, range.Hi, random.Next(-10, 11))).ToList();
            var expected = Enumerable.Range(0, n)
                .Select(i => (long)updates.Where(u => u.Lo <= i && i < u.Hi).Sum(u => u.Delta));
            Assert.Equal(expected, RangeAdds.Apply(n, updates));
        }
        Assert.Empty(RangeAdds.Apply(0, [new(0, 0, 7)]));
        Assert.Equal([3_000_000_000], RangeAdds.Apply(1, [new(0, 1, 2_000_000_000), new(0, 1, 1_000_000_000)]));
    }

    [Fact]
    public void Fenwick_matches_a_plain_array()
    {
        var random = new Random(2);
        for (var round = 0; round < 200; round++)
        {
            var n = random.Next(20);
            var plain = Numbers(random, n, -9, 9);
            var f = new Fenwick(plain);
            plain = [.. plain];
            Assert.Equal(n, f.Count);
            for (var step = 0; step < 40; step++)
            {
                if (n > 0 && random.Next(2) == 0)
                {
                    var (i, value) = (random.Next(n), random.Next(-9, 10));
                    if (random.Next(2) == 0)
                    {
                        f[i] = plain[i] = value;
                    }
                    else
                    {
                        f.Add(i, value);
                        plain[i] += value;
                    }
                    Assert.Equal(plain[i], f[i]);
                }
                var (lo, hi) = RandomRange(random, n);
                Assert.Equal(plain[lo..hi].Sum(), f.Sum(lo, hi));
            }
        }
    }

    [Fact]
    public void The_constructor_copies_its_array()
    {
        long[] values = [1, 2, 3];
        var (f, sparse, tree) = (new Fenwick(values), new SparseMin(values), new MaxTree(values));
        (values[0], values[1]) = (100, -100);
        Assert.Equal((6, 1, 1), (f.Sum(0, 3), f[0], f.FirstReaching(2)));
        Assert.Equal(1, sparse.Min(0, 3));
        Assert.Equal(3, tree.Max(0, 3));
    }

    [Fact]
    public void Search_by_prefix_matches_a_scan()
    {
        var random = new Random(3);
        for (var round = 0; round < 300; round++)
        {
            var plain = Numbers(random, random.Next(1, 41), 0, 5);
            var f = new Fenwick(plain);
            for (var step = 0; step < 10; step++)
            {
                var i = random.Next(plain.Length);
                f[i] = plain[i] = random.Next(6);
                var target = random.Next(1, (int)plain.Sum() + 4);
                var expected = Enumerable.Range(0, plain.Length)
                    .Where(p => plain[..(p + 1)].Sum() >= target)
                    .DefaultIfEmpty(-1)
                    .First();
                Assert.Equal(expected, f.FirstReaching(target));
            }
        }
        Assert.Equal(-1, new Fenwick([]).FirstReaching(1));
        Assert.Equal(6, new Fenwick([0, 0, 0, 0, 0, 0, 1]).FirstReaching(1)); // zeros are skipped
    }

    [Fact]
    public void Search_by_prefix_needs_a_positive_target_and_no_negative_values()
    {
        var f = new Fenwick([2, -1, 4]);
        Assert.Throws<InvalidOperationException>(() => f.FirstReaching(1));
        f[1] = 0;
        Assert.Equal(2, f.FirstReaching(3));
        Assert.ThrowsAny<ArgumentException>(() => f.FirstReaching(0));
        f.Add(2, -10);
        Assert.Throws<InvalidOperationException>(() => f.FirstReaching(1));
        f.Add(2, 10);
        Assert.Equal(0, f.FirstReaching(1));
    }

    [Fact]
    public void Sparse_min_and_max_tree_match_loops()
    {
        var random = new Random(4);
        for (var round = 0; round < 200; round++)
        {
            var n = random.Next(1, 31);
            var plain = Numbers(random, n, -6, 6); // small values: many ties
            var (sparse, tree) = (new SparseMin(plain), new MaxTree(plain));
            for (var step = 0; step < 30; step++)
            {
                var (lo, hi) = RandomRange(random, n, least: 1);
                Assert.Equal(plain[lo..hi].Min(), sparse.Min(lo, hi));
            }
            plain = [.. plain];
            for (var step = 0; step < 30; step++)
            {
                if (random.Next(2) == 0)
                {
                    var i = random.Next(n);
                    tree[i] = plain[i] = random.Next(-6, 7);
                }
                var (lo, hi) = RandomRange(random, n, least: 1);
                var max = plain[lo..hi].Max();
                Assert.Equal(max, tree.Max(lo, hi));
                Assert.Equal(Array.IndexOf(plain, max, lo), tree.ArgMax(lo, hi));
            }
        }
    }

    [Theory]
    [InlineData(-1, 2)]
    [InlineData(0, 4)]
    [InlineData(2, 1)]
    public void Bad_ranges_are_refused(int lo, int hi)
    {
        Assert.Throws<ArgumentOutOfRangeException>(() => new Fenwick([4, 5, 6]).Sum(lo, hi));
        Assert.Throws<ArgumentOutOfRangeException>(() => new SparseMin([4, 5, 6]).Min(lo, hi));
        Assert.Throws<ArgumentOutOfRangeException>(() => new MaxTree([4, 5, 6]).ArgMax(lo, hi));
        Assert.Throws<ArgumentOutOfRangeException>(() => RangeAdds.Apply(3, [new(lo, hi, 1)]));
    }

    [Fact]
    public void Bad_indexes_and_empty_ranges_are_refused()
    {
        var f = new Fenwick([4, 5, 6]);
        var tree = new MaxTree([4, 5, 6]);
        Assert.All([3, -1], outside =>
        {
            Assert.Throws<ArgumentOutOfRangeException>(() => f.Add(outside, 1));
            Assert.Throws<ArgumentOutOfRangeException>(() => f[outside] = 1);
            Assert.Throws<ArgumentOutOfRangeException>(() => f[outside]);
            Assert.Throws<ArgumentOutOfRangeException>(() => tree[outside] = 1);
        });
        Assert.ThrowsAny<ArgumentException>(() => new SparseMin([4, 5, 6]).Min(1, 1));
        Assert.ThrowsAny<ArgumentException>(() => tree.Max(2, 2));
        Assert.ThrowsAny<ArgumentException>(() => RangeAdds.Apply(-1, []));
        Assert.Equal(0, f.Sum(1, 1));
        Assert.Equal(15, f.Sum(0, 3)); // nothing above changed the values
    }

    // ---- scale ----

    [Fact]
    public void Many_range_adds()
    {
        const int N = 300_000;
        var random = new Random(5);
        Update[] updates =
            [.. Enumerable.Range(0, N).Select(_ => new Update(random.Next(N / 10), N - random.Next(N / 10), 1))];
        Limit.Within(Seconds, () => Assert.Equal(N, RangeAdds.Apply(N, updates)[N / 2]));
    }

    [Fact]
    public void Fenwick_with_a_million_values()
    {
        const int N = 1_000_000;
        var random = new Random(6);
        var values = Numbers(random, N, 0, 100);
        Limit.Within(Seconds, () =>
        {
            var f = new Fenwick(values);
            for (var step = 0; step < 400_000; step++)
            {
                f.Add(random.Next(N), random.Next(10));
                var lo = random.Next(N / 2);
                Assert.True(f.Sum(lo, lo + N / 2) > 0);
                Assert.True(f.FirstReaching(random.Next(1, 45_000_000)) >= 0); // the total is about 50 million
            }
        });
    }

    [Fact]
    public void Sparse_min_with_half_a_million_values()
    {
        const int N = 500_000;
        var random = new Random(7);
        var values = Numbers(random, N, -1_000_000, 1_000_000);
        Limit.Within(Seconds, () =>
        {
            var sparse = new SparseMin(values);
            for (var step = 0; step < 2_000_000; step++)
            {
                var lo = random.Next(N / 2);
                Assert.True(sparse.Min(lo, lo + 1 + random.Next(N / 2)) <= values[lo]);
            }
        });
    }

    [Fact]
    public void Max_tree_with_half_a_million_values()
    {
        const int N = 500_000;
        var random = new Random(8);
        var values = Numbers(random, N, -1_000_000, 1_000_000);
        Limit.Within(Seconds, () =>
        {
            var tree = new MaxTree(values);
            for (var step = 0; step < 500_000; step++)
            {
                tree[random.Next(N)] = random.Next(-1_000_000, 1_000_000);
                var (lo, length) = (random.Next(N / 2), random.Next(1, N / 2));
                Assert.InRange(tree.ArgMax(lo, lo + length), lo, lo + length - 1);
            }
        });
    }
}
