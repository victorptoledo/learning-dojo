namespace Dojo;

/// <summary>The minimum of a range of fixed values in O(1).</summary>
public sealed class SparseMin
{
    /// <summary>table[k][i]: the minimum of the 2^k values from i.</summary>
    private readonly List<long[]> table;

    public SparseMin(IEnumerable<long> values)
    {
        table = [[.. values]];
        for (var width = 1; 2 * width <= table[0].Length; width *= 2)
        {
            var previous = table[^1];
            var level = new long[previous.Length - width];
            for (var i = 0; i < level.Length; i++)
            {
                level[i] = Math.Min(previous[i], previous[i + width]);
            }
            table.Add(level);
        }
    }

    /// <summary>The minimum of [lo, hi), which cannot be empty.</summary>
    public long Min(int lo, int hi)
    {
        Check.Range(lo, hi, table[0].Length);
        Check.NotEmpty(lo, hi);
        var k = int.Log2(hi - lo);
        return Math.Min(table[k][lo], table[k][hi - (1 << k)]);
    }
}
