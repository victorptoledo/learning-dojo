using Xunit;

namespace Dojo.Tests;

public class BloomFilterGradingTests
{
    private static BloomFilter Filled()
    {
        var filter = BloomFilter.ForCapacity(10_000, 0.01);
        for (var i = 0; i < 10_000; i++)
        {
            filter.Add($"in-{i}");
        }
        return filter;
    }

    private static HashSet<int> Positions(string item)
    {
        var (h1, h2) = Hashing.Hash128(item);
        return [.. new ulong[] { 0, 1, 2 }.Select(i => (int)(unchecked(h1 + i * h2) % 1000))];
    }

    [Fact]
    public void The_bits_set_are_the_double_hashing_positions()
    {
        var filter = new BloomFilter(1000, 3);
        filter.Add("x");
        var positions = Positions("x");
        Assert.Equal(positions.Count, filter.BitsSet);
        Assert.Equal(1, filter.ItemsAdded);
        Assert.True(filter.MightContain("x"));
        for (var i = 0; i < 3000; i++)
        {
            Assert.Equal(Positions($"probe-{i}").IsSubsetOf(positions), filter.MightContain($"probe-{i}"));
        }
    }

    [Fact]
    public void There_are_no_false_negatives()
    {
        var filter = Filled();
        for (var i = 0; i < 10_000; i++)
        {
            Assert.True(filter.MightContain($"in-{i}"), $"in-{i} was added");
        }
    }

    [Fact]
    public void The_false_positive_rate_stays_close_to_the_target()
    {
        var filter = Filled();
        var rate = Enumerable.Range(0, 100_000).Count(i => filter.MightContain($"out-{i}")) / 100_000.0;
        Assert.True(rate < 0.02, $"false-positive rate {rate}");
        Assert.True(rate > 0.002, $"a rate of {rate} means the filter is far bigger or uses other positions");
    }

    [Theory]
    [InlineData(1000, 0.01, 9586, 7)]
    [InlineData(1000, 0.001, 14378, 10)]
    [InlineData(1, 0.5, 2, 1)]
    public void Capacity_sizing_follows_the_formulas(long items, double rate, int bits, int hashes)
    {
        var filter = BloomFilter.ForCapacity(items, rate);
        Assert.Equal((bits, hashes), (filter.BitCount, filter.HashCount));
    }

    [Fact]
    public void The_expected_rate_grows_with_the_items()
    {
        var filter = BloomFilter.ForCapacity(1000, 0.01);
        Assert.Equal(0, filter.ExpectedFalsePositiveRate());
        for (var i = 0; i < 1000; i++)
        {
            filter.Add($"item-{i}");
        }
        Assert.InRange(filter.ExpectedFalsePositiveRate(), 0.008, 0.012);
        for (var i = 1000; i < 3000; i++)
        {
            filter.Add($"item-{i}");
        }
        Assert.True(filter.ExpectedFalsePositiveRate() > 0.1, "an overfilled filter degrades");
        Assert.Equal(3000, filter.ItemsAdded);
    }

    [Fact]
    public void Adding_the_same_item_again_sets_no_new_bits()
    {
        var filter = new BloomFilter(4096, 5);
        filter.Add("same");
        var bits = filter.BitsSet;
        filter.Add("same");
        Assert.Equal(bits, filter.BitsSet);
        Assert.Equal(2, filter.ItemsAdded);
        Assert.False(new BloomFilter(4096, 5).MightContain("same"));
    }

    [Fact]
    public void Impossible_filters_are_refused()
    {
        Assert.ThrowsAny<ArgumentException>(() => new BloomFilter(0, 3));
        Assert.ThrowsAny<ArgumentException>(() => new BloomFilter(100, 0));
        Assert.ThrowsAny<ArgumentException>(() => BloomFilter.ForCapacity(0, 0.01));
        Assert.ThrowsAny<ArgumentException>(() => BloomFilter.ForCapacity(100, 0));
        Assert.ThrowsAny<ArgumentException>(() => BloomFilter.ForCapacity(100, 1));
        Assert.ThrowsAny<ArgumentException>(() => BloomFilter.ForCapacity(long.MaxValue / 4, 0.01));
    }
}
