using Xunit;

namespace Dojo.Tests;

public class DpGradingTests
{
    private const double Seconds = 4;

    private static int[] Numbers(Random random, int length, int low, int high) =>
        [.. Enumerable.Range(0, length).Select(_ => random.Next(low, high))];

    private static string Text(Random random, int length) => string.Concat(random.GetItems("abc".AsSpan(), length));

    // ---- brute force references for small inputs ----

    private static long SlowPaths(bool[,] blocked, int r = 0, int c = 0)
    {
        var (rows, columns) = (blocked.GetLength(0), blocked.GetLength(1));
        if (r == rows || c == columns || blocked[r, c])
        {
            return 0;
        }
        return (r, c) == (rows - 1, columns - 1) ? 1 : SlowPaths(blocked, r + 1, c) + SlowPaths(blocked, r, c + 1);
    }

    private static int SlowEdit(string a, string b)
    {
        if (a == "" || b == "")
        {
            return a.Length + b.Length;
        }
        return a[0] == b[0]
            ? SlowEdit(a[1..], b[1..])
            : 1 + new[] { SlowEdit(a[1..], b[1..]), SlowEdit(a[1..], b), SlowEdit(a, b[1..]) }.Min();
    }

    private static int SlowLis(int[] values, int last = int.MinValue)
    {
        if (values.Length == 0)
        {
            return 0;
        }
        var without = SlowLis(values[1..], last);
        return values[0] > last ? Math.Max(without, 1 + SlowLis(values[1..], values[0])) : without;
    }

    private static long SlowKnapsack(int[] weights, int[] values, int capacity)
    {
        if (weights.Length == 0)
        {
            return 0;
        }
        var without = SlowKnapsack(weights[1..], values[1..], capacity);
        return weights[0] > capacity
            ? without
            : Math.Max(without, values[0] + SlowKnapsack(weights[1..], values[1..], capacity - weights[0]));
    }

    private static int? SlowCoins(int[] coins, int amount) => amount == 0
        ? 0
        : coins.Where(coin => coin <= amount).Min(coin => 1 + SlowCoins(coins, amount - coin));

    private static bool SlowBreak(string text, IReadOnlySet<string> words) =>
        text == "" || words.Any(word => text.StartsWith(word, StringComparison.Ordinal) && SlowBreak(text[word.Length..], words));

    // ---- small inputs ----

    [Fact]
    public void Grid_paths_match_brute_force()
    {
        var random = new Random(61);
        for (var round = 0; round < 300; round++)
        {
            var blocked = new bool[random.Next(1, 7), random.Next(1, 7)];
            for (var walls = random.Next(8); walls > 0; walls--)
            {
                blocked[random.Next(blocked.GetLength(0)), random.Next(blocked.GetLength(1))] = true;
            }
            Assert.Equal(SlowPaths(blocked), Dp.GridPaths(blocked));
        }
        Assert.Equal(1, Dp.GridPaths(new bool[1, 1]));
        Assert.Equal(0, Dp.GridPaths(new[,] { { true } }));
    }

    [Fact]
    public void Edit_distance_matches_brute_force()
    {
        var random = new Random(62);
        for (var round = 0; round < 300; round++)
        {
            var (a, b) = (Text(random, random.Next(7)), Text(random, random.Next(7)));
            Assert.Equal((a, b, SlowEdit(a, b)), (a, b, Dp.EditDistance(a, b)));
        }
        Assert.Equal(0, Dp.EditDistance("", ""));
    }

    [Fact]
    public void Lis_matches_brute_force()
    {
        var random = new Random(63);
        for (var round = 0; round < 300; round++)
        {
            var values = Numbers(random, random.Next(12), 0, 6);
            Assert.Equal(SlowLis(values), Dp.LongestIncreasingSubsequence(values));
        }
        Assert.Equal(1, Dp.LongestIncreasingSubsequence([5, 5, 5])); // strictly increasing
    }

    [Fact]
    public void Knapsack_matches_brute_force()
    {
        var random = new Random(64);
        for (var round = 0; round < 300; round++)
        {
            var (size, capacity) = (random.Next(10), random.Next(30));
            var (weights, values) = (Numbers(random, size, 0, 10), Numbers(random, size, 0, 20));
            Assert.Equal(SlowKnapsack(weights, values, capacity), Dp.Knapsack(weights, values, capacity));
        }
    }

    [Fact]
    public void Min_coins_matches_brute_force_and_beats_greedy()
    {
        var random = new Random(65);
        for (var round = 0; round < 300; round++)
        {
            int[] coins = [.. Numbers(random, random.Next(1, 4), 2, 9).Distinct()];
            var amount = random.Next(20);
            Assert.Equal(SlowCoins(coins, amount) ?? -1, Dp.MinCoins(coins, amount));
        }
        Assert.Equal(2, Dp.MinCoins([1, 3, 4], 6));
        Assert.Equal(-1, Dp.MinCoins([2], 3));
        Assert.Equal(0, Dp.MinCoins([7], 0));
    }

    [Fact]
    public void Word_break_matches_brute_force()
    {
        var random = new Random(66);
        for (var round = 0; round < 300; round++)
        {
            var words = Enumerable.Range(0, 3).Select(_ => Text(random, random.Next(1, 4))).ToHashSet();
            var text = Text(random, random.Next(11));
            Assert.Equal((text, SlowBreak(text, words)), (text, Dp.WordBreak(text, words)));
        }
        Assert.True(Dp.WordBreak("", new HashSet<string> { "a" }));
        Assert.False(Dp.WordBreak("a", new HashSet<string>()));
    }

    // ---- large inputs ----

    [Fact]
    public void A_large_open_grid_needs_a_table()
    {
        var open = new bool[1_500, 1_500];
        var wall = new bool[1_500, 1_500];
        for (var c = 0; c < 1_500; c++)
        {
            wall[700, c] = true;
        }
        Limit.Within(Seconds, () =>
        {
            Assert.InRange(Dp.GridPaths(open), 1, Dp.Mod - 1);
            Assert.Equal(0, Dp.GridPaths(wall));
            Assert.Equal(2_000, Dp.GridPaths(new bool[2, 2_000]));
        });
    }

    [Fact]
    public void Long_strings_have_an_edit_distance()
    {
        var a = Text(new Random(67), 3_000);
        var b = string.Concat(a.Select((c, i) => i % 100 == 0 ? 'z' : c)); // 30 substitutions
        Limit.Within(Seconds, () =>
        {
            Assert.Equal(30, Dp.EditDistance(a, b));
            Assert.Equal(3_000, Dp.EditDistance(a, ""));
        });
    }

    [Fact]
    public void Lis_of_two_hundred_thousand_values_is_n_log_n()
    {
        const int Size = 200_000;
        int[] increasing = [.. Enumerable.Range(0, Size)];
        int[] zigzag = [.. increasing.Select(i => i % 2 == 0 ? i : i - 2)];
        Limit.Within(Seconds, () =>
        {
            Assert.Equal(Size, Dp.LongestIncreasingSubsequence(increasing));
            Assert.InRange(Dp.LongestIncreasingSubsequence(zigzag), Size / 2, Size / 2 + 1);
        });
    }

    [Fact]
    public void Knapsack_and_coins_with_large_capacities()
    {
        var random = new Random(68);
        var (weights, values) = (Numbers(random, 200, 1, 1_000), Numbers(random, 200, 1, 1_000));
        Limit.Within(Seconds, () =>
        {
            Assert.InRange(Dp.Knapsack(weights, values, 50_000), 1, values.Sum());
            Assert.Equal(values.Sum(), Dp.Knapsack(weights, values, weights.Sum())); // everything fits
            Assert.Equal(100, Dp.MinCoins([7, 11, 13, 101, 997, 2_003, 5_003, 10_007], 1_000_700));
        });
        Assert.Equal(4_000_000_000, Dp.Knapsack([1, 1], [2_000_000_000, 2_000_000_000], 2));
    }

    [Fact]
    public void Word_break_with_many_overlapping_splits()
    {
        var words = Enumerable.Range(1, 20).Select(length => new string('a', length)).ToHashSet();
        var text = new string('a', 3_000);
        Limit.Within(Seconds, () =>
        {
            Assert.True(Dp.WordBreak(text, words));
            Assert.False(Dp.WordBreak(text + "b", words));
        });
    }
}
