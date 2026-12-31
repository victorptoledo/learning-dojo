namespace Dojo;

/// <summary>Changes of one value, and the maximum of a range and its first position, in O(log n).</summary>
public sealed class MaxTree
{
    private readonly long[] values;
    private readonly int[] best; // the position of the maximum of each node

    public MaxTree(IEnumerable<long> values)
    {
        this.values = [.. values];
        var n = this.values.Length;
        best = [.. new int[n], .. Enumerable.Range(0, n)];
        for (var node = n - 1; node > 0; node--)
        {
            Update(node);
        }
    }

    public long this[int index]
    {
        set
        {
            Check.Index(index, values.Length);
            values[index] = value;
            for (var node = (index + values.Length) / 2; node > 0; node /= 2)
            {
                Update(node);
            }
        }
    }

    /// <summary>The maximum of [lo, hi), which cannot be empty.</summary>
    public long Max(int lo, int hi)
    {
        return values[ArgMax(lo, hi)];
    }

    /// <summary>The first position of the maximum of [lo, hi).</summary>
    public int ArgMax(int lo, int hi)
    {
        var n = values.Length;
        Check.Range(lo, hi, n);
        Check.NotEmpty(lo, hi);
        var result = lo;
        for (var (low, high) = (lo + n, hi + n); low < high; low /= 2, high /= 2)
        {
            if (low % 2 == 1)
            {
                result = Better(result, best[low++]);
            }
            if (high % 2 == 1)
            {
                result = Better(result, best[--high]);
            }
        }
        return result;
    }

    private void Update(int node) => best[node] = Better(best[2 * node], best[2 * node + 1]);

    private int Better(int a, int b) =>
        values[a] > values[b] || (values[a] == values[b] && a < b) ? a : b;
}
