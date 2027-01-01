using Xunit;

namespace Dojo.Tests;

public class SequencesGradingTests
{
    private const int Big = 200_000;
    private const double Seconds = 3;

    /// <summary>Every contiguous, non-empty subarray: slow, but obviously right.</summary>
    private static IEnumerable<T[]> Subarrays<T>(T[] values) =>
        from i in Enumerable.Range(0, values.Length)
        from length in Enumerable.Range(1, values.Length - i)
        select values[i..(i + length)];

    private static int[] RandomArray(Random random, int low, int high) =>
        [.. Enumerable.Range(0, random.Next(12)).Select(_ => random.Next(low, high + 1))];

    // ---- small inputs against slow answers ----

    [Fact]
    public void Pair_with_sum_matches_on_small_random_inputs()
    {
        var random = new Random(1);
        for (var round = 0; round < 500; round++)
        {
            int[] values = [.. RandomArray(random, -10, 9).Order()];
            var target = random.Next(-15, 15);
            var pairs = from i in Enumerable.Range(0, values.Length)
                        from j in Enumerable.Range(i + 1, values.Length - i - 1).Reverse()
                        where values[i] + values[j] == target
                        select ((int, int)?)(i, j);
            Assert.Equal(pairs.FirstOrDefault(), Sequences.PairWithSum(values, target));
        }
        Assert.Null(Sequences.PairWithSum([], 3));
        Assert.Null(Sequences.PairWithSum([4], 8));
        Assert.Null(Sequences.PairWithSum([int.MaxValue, int.MaxValue], -2)); // no int overflow
    }

    [Fact]
    public void Longest_unique_run_matches_on_small_random_inputs()
    {
        var random = new Random(2);
        Assert.Equal(0, Sequences.LongestUniqueRun(""));
        Assert.Equal(1, Sequences.LongestUniqueRun("aaaa"));
        Assert.Equal(3, Sequences.LongestUniqueRun("pwwkew"));
        Assert.Equal(2, Sequences.LongestUniqueRun("abba"));
        for (var round = 0; round < 500; round++)
        {
            var text = random.GetItems("abcde".AsSpan(), random.Next(15));
            var expected = Subarrays(text).Where(run => run.Distinct().Count() == run.Length)
                .Select(run => run.Length).DefaultIfEmpty(0).Max();
            Assert.Equal(expected, Sequences.LongestUniqueRun(new string(text)));
        }
    }

    [Fact]
    public void Next_greater_matches_on_small_random_inputs()
    {
        var random = new Random(3);
        for (var round = 0; round < 500; round++)
        {
            var values = RandomArray(random, 0, 5);
            var expected = values.Select((value, i) => values.Skip(i).FirstOrDefault(other => other > value, -1));
            Assert.Equal(expected, Sequences.NextGreater(values));
        }
    }

    [Theory]
    [InlineData("", true)]
    [InlineData("no brackets at all", true)]
    [InlineData("{[()()]}([])", true)]
    [InlineData("((", false)]
    [InlineData("))", false)]
    [InlineData("(]", false)]
    [InlineData("([)]", false)]
    [InlineData("}{", false)]
    [InlineData("a(b)c)", false)]
    public void Balanced_brackets(string text, bool expected) => Assert.Equal(expected, Sequences.Balanced(text));

    [Fact]
    public void Subarray_sums_match_on_small_random_inputs()
    {
        var random = new Random(4);
        Assert.Equal(4, Sequences.CountSubarraysWithSum([3, -3, 3, -3], 0));
        Assert.Equal(0, Sequences.CountSubarraysWithSum([], 0));
        for (var round = 0; round < 500; round++)
        {
            var values = RandomArray(random, -3, 3);
            var k = random.Next(-3, 4);
            Assert.Equal(Subarrays(values).Count(run => run.Sum() == k), Sequences.CountSubarraysWithSum(values, k));
        }
    }

    [Fact]
    public void Shortest_window_matches_on_small_random_inputs()
    {
        var random = new Random(5);
        Assert.Equal(0, Sequences.ShortestWindowWithSum([1, 1, 1], 10));
        Assert.Equal(1, Sequences.ShortestWindowWithSum([1, 9, 1], 9));
        for (var round = 0; round < 500; round++)
        {
            var values = RandomArray(random, 1, 7);
            var atLeast = random.Next(1, 31);
            var expected = Subarrays(values).Where(run => run.Sum() >= atLeast)
                .Select(run => run.Length).DefaultIfEmpty(0).Min();
            Assert.Equal(expected, Sequences.ShortestWindowWithSum(values, atLeast));
        }
    }

    // ---- large inputs: only linear answers finish in time ----

    [Fact]
    public void Large_pair_with_sum_is_linear()
    {
        int[] evens = [.. Enumerable.Range(0, Big).Select(i => 2 * i)];
        Limit.Within(Seconds, () =>
        {
            Assert.Null(Sequences.PairWithSum(evens, 1)); // every sum is even
            Assert.Equal((Big - 2, Big - 1), Sequences.PairWithSum(evens, 4 * Big - 6));
        });
    }

    [Fact]
    public void Large_unique_run_is_linear()
    {
        var repeated = string.Concat(Enumerable.Range(0, Big).Select(i => (char)('A' + i % 50)));
        var distinct = string.Concat(Enumerable.Range(0, 50_000).Select(i => (char)(0x100 + i)));
        Limit.Within(Seconds, () =>
        {
            Assert.Equal(50, Sequences.LongestUniqueRun(repeated));
            Assert.Equal(50_000, Sequences.LongestUniqueRun(distinct));
        });
    }

    [Fact]
    public void Large_next_greater_is_linear()
    {
        int[] decreasing = [.. Enumerable.Range(2, Big - 1).Reverse(), Big + 2];
        Limit.Within(Seconds, () =>
        {
            var answer = Sequences.NextGreater(decreasing);
            Assert.Equal(Big + 2, answer[0]);
            Assert.Equal(-1, answer[^1]);
        });
    }

    [Fact]
    public void Large_balanced_is_linear()
    {
        var text = string.Concat(Enumerable.Repeat("([{", Big).Concat(Enumerable.Repeat("}])", Big)));
        Limit.Within(Seconds, () => Assert.True(Sequences.Balanced(text)));
    }

    [Fact]
    public void Large_subarray_count_is_linear() => Limit.Within(Seconds, () =>
        Assert.Equal((long)Big * (Big + 1) / 2, Sequences.CountSubarraysWithSum(new int[Big], 0)));

    [Fact]
    public void Large_shortest_window_is_linear()
    {
        int[] ones = [.. Enumerable.Repeat(1, Big - 1), 1_000];
        Limit.Within(Seconds, () =>
        {
            Assert.Equal(1, Sequences.ShortestWindowWithSum(ones, 1_000));
            Assert.Equal(Big / 2, Sequences.ShortestWindowWithSum(ones, Big / 2 + 999));
        });
    }
}
