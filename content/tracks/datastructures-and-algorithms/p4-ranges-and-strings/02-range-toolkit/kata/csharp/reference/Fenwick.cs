namespace Dojo;

/// <summary>Changes of one value and sums of a range in O(log n), and a search by prefix.</summary>
public sealed class Fenwick
{
    private readonly long[] values;
    private readonly long[] tree; // 1-based
    private int negatives;

    public Fenwick(IEnumerable<long> values)
    {
        this.values = [.. values];
        negatives = this.values.Count(value => value < 0);
        tree = [0, .. this.values];
        for (var i = 1; i < tree.Length; i++)
        {
            var parent = i + (i & -i);
            if (parent < tree.Length)
            {
                tree[parent] += tree[i];
            }
        }
    }

    public int Count => values.Length;

    public long this[int index]
    {
        get
        {
            Check.Index(index, Count);
            return values[index];
        }
        set
        {
            var old = this[index];
            negatives += (value < 0 ? 1 : 0) - (old < 0 ? 1 : 0);
            values[index] = value;
            for (var i = index + 1; i < tree.Length; i += i & -i)
            {
                tree[i] += value - old;
            }
        }
    }

    public void Add(int index, long delta)
    {
        this[index] += delta;
    }

    /// <summary>The sum of the values in [lo, hi).</summary>
    public long Sum(int lo, int hi)
    {
        Check.Range(lo, hi, Count);
        return Prefix(hi) - Prefix(lo);
    }

    /// <summary>The smallest p such that the values of [0, p] add up to the target, or -1.</summary>
    public int FirstReaching(long target)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(target, 1);
        if (negatives > 0)
        {
            throw new InvalidOperationException("a negative value breaks the search by prefix");
        }
        var position = 0; // how many values are known to add up to less than the target
        for (var step = 1 << int.Log2(Math.Max(1, Count)); step > 0; step /= 2)
        {
            var next = position + step;
            if (next <= Count && tree[next] < target)
            {
                position = next;
                target -= tree[next];
            }
        }
        return position < Count ? position : -1;
    }

    private long Prefix(int count)
    {
        var total = 0L;
        for (var i = count; i > 0; i -= i & -i)
        {
            total += tree[i];
        }
        return total;
    }
}
