using Xunit;

namespace Dojo.Tests;

public class ChainedHashMapGradingTests
{
    /// <summary>A key whose hash code is always the same: only Equals tells two keys apart.</summary>
    private sealed record BadKey(int Id)
    {
        public override int GetHashCode() => 42;
    }

    private static int? Read<TKey>(ChainedHashMap<TKey, int> map, TKey key)
        where TKey : notnull => map.TryGetValue(key, out var value) ? value : null;

    [Fact]
    public void Random_operations_match_a_dictionary()
    {
        var random = new Random(11);
        var expected = new Dictionary<string, int>();
        var actual = new ChainedHashMap<string, int>();
        for (var step = 0; step < 50_000; step++)
        {
            var key = $"k{random.Next(5_000)}";
            switch (random.Next(4))
            {
                case 0 or 1:
                    Assert.Equal(!expected.ContainsKey(key), actual.Set(key, step));
                    expected[key] = step;
                    break;
                case 2:
                    Assert.Equal(expected.Remove(key, out var want), actual.Remove(key, out var got));
                    Assert.Equal(want, got);
                    break;
                default:
                    Assert.Equal(expected.TryGetValue(key, out var value) ? value : null, Read(actual, key));
                    Assert.Equal(expected.ContainsKey(key), actual.ContainsKey(key));
                    break;
            }
            Assert.Equal(expected.Count, actual.Count);
        }
        Assert.Equal(expected.Keys.Order(), actual.Keys.Order());
    }

    [Fact]
    public void Null_keys_are_refused_and_null_values_are_kept()
    {
        var map = new ChainedHashMap<string, string?>();
        Assert.Throws<ArgumentNullException>(() => map.Set(null!, "x"));
        Assert.Throws<ArgumentNullException>(() => map.TryGetValue(null!, out _));
        Assert.Throws<ArgumentNullException>(() => map.Remove(null!, out _));
        Assert.Equal(0, map.Count);
        Assert.True(map.Set("k", null));
        Assert.True(map.TryGetValue("k", out var value));
        Assert.Null(value);
        Assert.False(map.ContainsKey("other"));
        Assert.False(map.Remove("other", out _));
        Assert.Equal(1, map.Count);
    }

    [Fact]
    public void Colliding_hash_codes_are_told_apart_by_equals()
    {
        var map = new ChainedHashMap<BadKey, int>();
        for (var i = 0; i < 2_000; i++)
        {
            map.Set(new BadKey(i), i);
        }
        Assert.Equal(2_000, map.Count);
        Assert.True(map.LongestChain() == 2_000, "every key shares one bucket");
        for (var i = 0; i < 2_000; i += 7)
        {
            Assert.Equal(i, Read(map, new BadKey(i)));
        }
        Assert.All([10, 0, 1_999], i => // in the middle and at both ends of the chain
        {
            Assert.True(map.Remove(new BadKey(i), out var removed));
            Assert.Equal(i, removed);
            Assert.Null(Read(map, new BadKey(i)));
        });
        Assert.Equal(1_997, map.Count);
    }

    [Fact]
    public void The_table_doubles_at_a_load_factor_of_three_quarters()
    {
        var map = new ChainedHashMap<int, int>();
        for (var i = 1; i <= 12; i++)
        {
            map.Set(i, i);
        }
        Assert.True(map.BucketCount == 16, "12 of 16 is exactly 0.75");
        map.Set(13, 13);
        Assert.Equal(32, map.BucketCount);
        map.Set(13, 14);
        Assert.True(map.Count == 13, "replacing does not add");
        for (var i = 0; i < 100_000; i++)
        {
            map.Set(1_000 + i, i);
            Assert.True(map.Count <= map.BucketCount * 0.75);
        }
        Assert.Equal(262_144, map.BucketCount);
    }

    [Fact]
    public void Keys_that_differ_only_in_high_bits_are_spread()
    {
        var map = new ChainedHashMap<int, int>();
        Limit.Within(4, () =>
        {
            for (var i = 0; i < 65_536; i++)
            {
                map.Set(i << 16, i);
            }
            for (var i = 0; i < 65_536; i++)
            {
                Assert.Equal(i, Read(map, i << 16));
            }
        });
        Assert.True(map.LongestChain() <= 16, $"the longest chain has {map.LongestChain()} entries");
    }

    [Fact]
    public void A_million_operations_are_fast() => Limit.Within(5, () =>
    {
        var map = new ChainedHashMap<int, int>();
        for (var i = 0; i < 1_000_000; i++)
        {
            map.Set(i * 31, i);
        }
        var sum = 0L;
        for (var i = 0; i < 1_000_000; i++)
        {
            sum += Read(map, i * 31) ?? 0;
        }
        Assert.Equal(499_999_500_000L, sum);
    });
}
