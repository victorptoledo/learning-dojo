using System.Collections;

namespace Dojo;

/// <summary>A Bloom filter: no false negatives, a tunable rate of false positives.</summary>
public sealed class BloomFilter
{
    public BloomFilter(int bits, int hashes)
    {
        throw new NotImplementedException("todo filter");
    }

    public int BitCount => throw new NotImplementedException("todo bit count");

    public int HashCount => throw new NotImplementedException("todo hash count");

    public int BitsSet => throw new NotImplementedException("todo bits set");

    public long ItemsAdded => throw new NotImplementedException("todo items added");

    /// <summary>A filter sized for this many items at this false-positive rate.</summary>
    public static BloomFilter ForCapacity(long expectedItems, double falsePositiveRate)
    {
        throw new NotImplementedException("todo size for a capacity");
    }

    public void Add(string item)
    {
        throw new NotImplementedException("todo add");
    }

    /// <summary>False: never added. True: probably added.</summary>
    public bool MightContain(string item)
    {
        throw new NotImplementedException("todo might contain");
    }

    /// <summary>(1 - e^(-k n / m))^k for the items added so far.</summary>
    public double ExpectedFalsePositiveRate()
    {
        throw new NotImplementedException("todo expected rate");
    }
}
