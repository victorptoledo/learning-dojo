namespace Dojo;

public static class RangeAdds
{
    /// <summary>n zeros after adding the delta of each update to the positions of [Lo, Hi).</summary>
    public static long[] Apply(int n, IEnumerable<Update> updates)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        var differences = new long[n + 1];
        foreach (var (lo, hi, delta) in updates)
        {
            Check.Range(lo, hi, n);
            differences[lo] += delta;
            differences[hi] -= delta;
        }
        var values = differences[..n];
        for (var i = 1; i < n; i++)
        {
            values[i] += values[i - 1];
        }
        return values;
    }
}

internal static class Check
{
    public static void Index(int index, int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(index);
        ArgumentOutOfRangeException.ThrowIfGreaterThanOrEqual(index, n);
    }

    public static void Range(int lo, int hi, int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(lo);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(lo, hi);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(hi, n);
    }

    public static void NotEmpty(int lo, int hi)
    {
        if (lo == hi)
        {
            throw new ArgumentException($"the range [{lo}, {hi}) is empty");
        }
    }
}
