namespace Dojo;

/// <summary>Changes of one value, and the maximum of a range and its first position, in O(log n).</summary>
public sealed class MaxTree
{
    public MaxTree(IEnumerable<long> values)
    {
        throw new NotImplementedException("todo max tree");
    }

    public long this[int index]
    {
        set => throw new NotImplementedException("todo set");
    }

    /// <summary>The maximum of [lo, hi), which cannot be empty.</summary>
    public long Max(int lo, int hi)
    {
        throw new NotImplementedException("todo max");
    }

    /// <summary>The first position of the maximum of [lo, hi).</summary>
    public int ArgMax(int lo, int hi)
    {
        throw new NotImplementedException("todo arg max");
    }
}
