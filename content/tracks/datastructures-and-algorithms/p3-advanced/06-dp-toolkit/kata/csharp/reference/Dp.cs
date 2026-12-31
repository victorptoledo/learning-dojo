namespace Dojo;

/// <summary>Classic dynamic programming problems.</summary>
public static class Dp
{
    public const long Mod = 1_000_000_007;

    /// <summary>The number of paths, right or down, from corner to corner, modulo Mod.</summary>
    public static long GridPaths(bool[,] blocked)
    {
        var (rows, columns) = (blocked.GetLength(0), blocked.GetLength(1));
        var row = new long[columns];
        row[0] = 1; // as if we came into the start from above
        for (var r = 0; r < rows; r++)
        {
            var fromLeft = 0L;
            for (var c = 0; c < columns; c++)
            {
                fromLeft = blocked[r, c] ? 0 : (row[c] + fromLeft) % Mod;
                row[c] = fromLeft;
            }
        }
        return row[^1];
    }

    /// <summary>The fewest insertions, deletions and substitutions that turn a into b.</summary>
    public static int EditDistance(string a, string b)
    {
        if (a.Length < b.Length)
        {
            (a, b) = (b, a);
        }
        int[] previous = [.. Enumerable.Range(0, b.Length + 1)];
        var current = new int[b.Length + 1];
        for (var i = 1; i <= a.Length; i++)
        {
            current[0] = i;
            for (var j = 1; j <= b.Length; j++)
            {
                var substitute = previous[j - 1] + (a[i - 1] == b[j - 1] ? 0 : 1);
                current[j] = Math.Min(substitute, Math.Min(previous[j], current[j - 1]) + 1);
            }
            (previous, current) = (current, previous);
        }
        return previous[^1];
    }

    /// <summary>The length of the longest strictly increasing subsequence.</summary>
    public static int LongestIncreasingSubsequence(int[] values)
    {
        var tails = new List<int>(); // tails[k]: the smallest end of an increasing run of length k + 1
        foreach (var value in values)
        {
            var i = tails.BinarySearch(value);
            if (i < 0)
            {
                i = ~i; // not found: the complement of the first larger tail
            }
            if (i == tails.Count)
            {
                tails.Add(value);
            }
            else
            {
                tails[i] = value;
            }
        }
        return tails.Count;
    }

    /// <summary>The largest total value within the capacity, each item at most once.</summary>
    public static long Knapsack(int[] weights, int[] values, int capacity)
    {
        var best = new long[capacity + 1];
        foreach (var (weight, value) in weights.Zip(values))
        {
            for (var c = capacity; c >= weight; c--) // high to low: each item once
            {
                best[c] = Math.Max(best[c], best[c - weight] + value);
            }
        }
        return best[capacity];
    }

    /// <summary>The fewest coins that sum to the amount, or -1.</summary>
    public static int MinCoins(int[] coins, int amount)
    {
        var unreachable = amount + 1; // more coins than any real answer
        var fewest = new int[amount + 1];
        Array.Fill(fewest, unreachable);
        fewest[0] = 0;
        foreach (var coin in coins)
        {
            for (var a = coin; a <= amount; a++) // low to high: each coin many times
            {
                fewest[a] = Math.Min(fewest[a], fewest[a - coin] + 1);
            }
        }
        return fewest[amount] == unreachable ? -1 : fewest[amount];
    }

    /// <summary>Whether the text can be split into words.</summary>
    public static bool WordBreak(string text, IReadOnlySet<string> words)
    {
        var longest = words.Select(word => word.Length).DefaultIfEmpty(0).Max();
        var can = new bool[text.Length + 1]; // can[i]: the first i characters can be split
        can[0] = true;
        for (var end = 1; end <= text.Length; end++)
        {
            for (var start = Math.Max(0, end - longest); start < end && !can[end]; start++)
            {
                can[end] = can[start] && words.Contains(text[start..end]);
            }
        }
        return can[^1];
    }
}
