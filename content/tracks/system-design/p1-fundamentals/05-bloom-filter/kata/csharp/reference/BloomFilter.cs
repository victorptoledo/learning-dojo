using System.Collections;

namespace Dojo;

/// <summary>A Bloom filter: no false negatives, a tunable rate of false positives.</summary>
public sealed class BloomFilter
{
    private static readonly double Ln2 = Math.Log(2);

    private readonly BitArray bits;

    public BloomFilter(int bits, int hashes)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(bits, 1);
        ArgumentOutOfRangeException.ThrowIfLessThan(hashes, 1);
        this.bits = new BitArray(bits);
        HashCount = hashes;
    }

    public int BitCount => bits.Length;

    public int HashCount { get; }

    public int BitsSet => bits.Cast<bool>().Count(bit => bit);

    public long ItemsAdded { get; private set; }

    /// <summary>A filter sized for this many items at this false-positive rate.</summary>
    public static BloomFilter ForCapacity(long expectedItems, double falsePositiveRate)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(expectedItems, 1);
        if (!(falsePositiveRate > 0 && falsePositiveRate < 1))
        {
            throw new ArgumentException("the false-positive rate must be between 0 and 1");
        }
        var m = Math.Ceiling(-expectedItems * Math.Log(falsePositiveRate) / (Ln2 * Ln2));
        if (m > int.MaxValue)
        {
            throw new ArgumentException($"too many bits for one filter: {m}");
        }
        return new BloomFilter((int)m, (int)Math.Max(1, Math.Round(m / expectedItems * Ln2)));
    }

    public void Add(string item)
    {
        foreach (var position in Positions(item))
        {
            bits[position] = true;
        }
        ItemsAdded++;
    }

    /// <summary>False: never added. True: probably added.</summary>
    public bool MightContain(string item)
    {
        return Positions(item).All(position => bits[position]);
    }

    /// <summary>(1 - e^(-k n / m))^k for the items added so far.</summary>
    public double ExpectedFalsePositiveRate()
    {
        return Math.Pow(1 - Math.Exp(-HashCount * (double)ItemsAdded / BitCount), HashCount);
    }

    private IEnumerable<int> Positions(string item)
    {
        var (h1, h2) = Hashing.Hash128(item);
        for (var i = 0; i < HashCount; i++)
        {
            yield return (int)(unchecked(h1 + (ulong)i * h2) % (ulong)BitCount);
        }
    }
}
