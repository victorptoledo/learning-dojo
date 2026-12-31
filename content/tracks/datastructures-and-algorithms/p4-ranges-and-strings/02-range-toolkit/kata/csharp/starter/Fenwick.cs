namespace Dojo;

/// <summary>Changes of one value and sums of a range in O(log n), and a search by prefix.</summary>
public sealed class Fenwick
{
    public Fenwick(IEnumerable<long> values)
    {
        throw new NotImplementedException("todo fenwick");
    }

    public int Count => throw new NotImplementedException("todo count");

    public long this[int index]
    {
        get => throw new NotImplementedException("todo get");
        set => throw new NotImplementedException("todo set");
    }

    public void Add(int index, long delta)
    {
        throw new NotImplementedException("todo add");
    }

    /// <summary>The sum of the values in [lo, hi).</summary>
    public long Sum(int lo, int hi)
    {
        throw new NotImplementedException("todo sum");
    }

    /// <summary>The smallest p such that the values of [0, p] add up to the target, or -1.</summary>
    public int FirstReaching(long target)
    {
        throw new NotImplementedException("todo first reaching");
    }
}
