namespace Dojo;

/// <summary>Classic dynamic programming problems.</summary>
public static class Dp
{
    public const long Mod = 1_000_000_007;

    /// <summary>The number of paths, right or down, from corner to corner, modulo Mod.</summary>
    public static long GridPaths(bool[,] blocked)
    {
        throw new NotImplementedException("todo grid paths");
    }

    /// <summary>The fewest insertions, deletions and substitutions that turn a into b.</summary>
    public static int EditDistance(string a, string b)
    {
        throw new NotImplementedException("todo edit distance");
    }

    /// <summary>The length of the longest strictly increasing subsequence.</summary>
    public static int LongestIncreasingSubsequence(int[] values)
    {
        throw new NotImplementedException("todo longest increasing subsequence");
    }

    /// <summary>The largest total value within the capacity, each item at most once.</summary>
    public static long Knapsack(int[] weights, int[] values, int capacity)
    {
        throw new NotImplementedException("todo knapsack");
    }

    /// <summary>The fewest coins that sum to the amount, or -1.</summary>
    public static int MinCoins(int[] coins, int amount)
    {
        throw new NotImplementedException("todo min coins");
    }

    /// <summary>Whether the text can be split into words.</summary>
    public static bool WordBreak(string text, IReadOnlySet<string> words)
    {
        throw new NotImplementedException("todo word break");
    }
}
