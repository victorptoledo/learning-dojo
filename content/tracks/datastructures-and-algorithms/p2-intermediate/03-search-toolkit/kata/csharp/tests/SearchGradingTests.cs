using Xunit;

namespace Dojo.Tests;

public class SearchGradingTests
{
    private const double Seconds = 3;

    private static int[] RandomArray(Random random, int length, int low, int high) =>
        [.. Enumerable.Range(0, length).Select(_ => random.Next(low, high + 1))];

    [Fact]
    public void Lower_bound_matches_a_scan()
    {
        var random = new Random(1);
        for (var round = 0; round < 2_000; round++)
        {
            int[] values = [.. RandomArray(random, random.Next(10), 0, 7).Order()];
            var target = random.Next(-1, 9);
            Assert.Equal(values.Count(value => value < target), Search.LowerBound(values, target));
        }
        Assert.Equal(0, Search.LowerBound([], 5));
    }

    [Fact]
    public void Lower_bound_is_logarithmic()
    {
        int[] big = [.. Enumerable.Range(0, 10_000_000)];
        Limit.Within(Seconds, () =>
        {
            for (var target = 9_800_000; target < big.Length; target++)
            {
                Assert.Equal(target, Search.LowerBound(big, target));
            }
        });
    }

    [Fact]
    public void Search_rotated_finds_every_value_at_every_rotation()
    {
        for (var size = 1; size <= 12; size++)
        {
            for (var shift = 0; shift < size; shift++)
            {
                int[] values = [.. Enumerable.Range(0, size).Select(i => 10 * ((i + shift) % size))];
                Assert.Equal(Enumerable.Range(0, size), values.Select(value => Search.SearchRotated(values, value)));
                Assert.Equal(-1, Search.SearchRotated(values, 5));
                Assert.Equal(-1, Search.SearchRotated(values, 1_000));
            }
        }
        Assert.Equal(-1, Search.SearchRotated([], 1));
    }

    [Fact]
    public void Search_rotated_is_logarithmic()
    {
        const int Size = 5_000_000;
        int[] values = [.. Enumerable.Range(0, Size).Select(i => (i + Size / 3) % Size)];
        Limit.Within(Seconds, () =>
        {
            for (var target = 0; target < Size; target += 25)
            {
                Assert.Equal(target, values[Search.SearchRotated(values, target)]);
            }
        });
    }

    private static int SlowShip(int[] weights, int days)
    {
        for (var capacity = weights.Max(); ; capacity++)
        {
            var (used, load) = (1, 0);
            foreach (var weight in weights)
            {
                if (load + weight > capacity)
                {
                    used++;
                    load = 0;
                }
                load += weight;
            }
            if (used <= days)
            {
                return capacity;
            }
        }
    }

    [Fact]
    public void Ship_capacity_matches_trying_every_capacity()
    {
        var random = new Random(3);
        for (var round = 0; round < 300; round++)
        {
            var weights = RandomArray(random, random.Next(1, 9), 1, 9);
            var days = random.Next(1, weights.Length + 1);
            Assert.Equal(SlowShip(weights, days), Search.MinShipCapacity(weights, days));
        }
        Assert.ThrowsAny<ArgumentException>(() => Search.MinShipCapacity([1], 0));
    }

    [Fact]
    public void Ship_capacity_searches_the_answer_not_every_capacity()
    {
        int[] weights = [.. Enumerable.Repeat(20_000, 200_000)]; // the sum does not fit in an int
        Limit.Within(Seconds, () =>
        {
            Assert.Equal(2_000_000_000, Search.MinShipCapacity(weights, 2)); // half the packages per day
            Assert.Equal(20_000, Search.MinShipCapacity(weights, 200_000));
        });
    }

    [Fact]
    public void Kth_smallest_matches_sorting_and_leaves_the_input_alone()
    {
        var random = new Random(4);
        for (var round = 0; round < 500; round++)
        {
            var values = RandomArray(random, random.Next(1, 16), -5, 4);
            int[] before = [.. values];
            var k = random.Next(1, values.Length + 1);
            Assert.Equal(values.Order().ElementAt(k - 1), Search.KthSmallest(values, k));
            Assert.Equal(before, values);
        }
        Assert.ThrowsAny<ArgumentException>(() => Search.KthSmallest([1, 2], 0));
        Assert.ThrowsAny<ArgumentException>(() => Search.KthSmallest([1, 2], 3));
    }

    [Fact]
    public void Kth_smallest_survives_sorted_and_repeated_inputs()
    {
        const int Size = 300_000;
        int[] sorted = [.. Enumerable.Range(0, Size)];
        int[] same = [.. Enumerable.Repeat(7, Size)];
        Limit.Within(Seconds, () => Assert.All([1, Size / 2, Size], k =>
        {
            Assert.Equal(k - 1, Search.KthSmallest(sorted, k));
            Assert.Equal(7, Search.KthSmallest(same, k));
        }));
    }

    [Fact]
    public void Inversions_match_counting_pairs()
    {
        var random = new Random(5);
        for (var round = 0; round < 500; round++)
        {
            var values = RandomArray(random, random.Next(20), 0, 5);
            int[] before = [.. values];
            var expected = values.Select((a, i) => values.Skip(i).Count(b => a > b)).Sum();
            Assert.Equal(expected, Search.CountInversions(values));
            Assert.Equal(before, values);
        }
    }

    [Fact]
    public void Inversions_are_counted_in_n_log_n()
    {
        const int Size = 300_000;
        int[] reversed = [.. Enumerable.Range(0, Size).Reverse()];
        Limit.Within(Seconds, () => Assert.Equal((long)Size * (Size - 1) / 2, Search.CountInversions(reversed)));
    }

    /// <summary>How many combinations sum to the target, without listing them.</summary>
    private static int NumberOfWays(int[] candidates, int target)
    {
        var ways = new int[target + 1];
        ways[0] = 1;
        foreach (var candidate in candidates)
        {
            for (var total = candidate; total <= target; total++)
            {
                ways[total] += ways[total - candidate];
            }
        }
        return ways[target];
    }

    [Theory]
    [InlineData(new[] { 2, 3, 5 }, 8)]
    [InlineData(new[] { 7, 3, 2 }, 18)]
    [InlineData(new[] { 2 }, 7)]
    [InlineData(new[] { 4, 9, 6 }, 30)]
    [InlineData(new[] { 3, 5, 7, 11, 13 }, 60)]
    public void Combinations_are_complete_valid_and_ordered(int[] candidates, int target)
    {
        int[] before = [.. candidates];
        var result = Search.CombinationSum(candidates, target);
        Assert.Equal(before, candidates);
        Assert.Equal(NumberOfWays(candidates, target), result.Count);
        Assert.All(result, combination =>
        {
            Assert.Equal(target, combination.Sum());
            Assert.Subset(candidates.ToHashSet(), combination.ToHashSet());
            Assert.Equal(combination.Order(), combination);
        });
        Assert.All(result.Zip(result.Skip(1)), pair => // lexicographic order, no duplicates
            Assert.True(pair.First.AsSpan().SequenceCompareTo(pair.Second) < 0));
    }

    [Fact]
    public void No_combination() => Assert.Empty(Search.CombinationSum([4, 6], 7));
}
