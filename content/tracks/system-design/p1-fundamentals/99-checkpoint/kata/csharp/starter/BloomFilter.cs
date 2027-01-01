using System.Collections;

namespace Dojo;

/// <summary>A Bloom filter (the Bloom Filter kata, solved).</summary>
public sealed class BloomFilter(int size, int hashes)
{
    private readonly BitArray bits = new(size);

    public static BloomFilter ForCapacity(long expectedItems, double falsePositiveRate)
    {
        var ln2 = Math.Log(2);
        var size = Math.Ceiling(-expectedItems * Math.Log(falsePositiveRate) / (ln2 * ln2));
        return new BloomFilter((int)size, (int)Math.Max(1, Math.Round(size / expectedItems * ln2)));
    }

    public void Add(string item)
    {
        foreach (var position in Positions(item))
        {
            bits[position] = true;
        }
    }

    public bool MightContain(string item) => Positions(item).All(position => bits[position]);

    private IEnumerable<int> Positions(string item)
    {
        var (h1, h2) = Hashing.Hash128(item);
        for (var i = 0; i < hashes; i++)
        {
            yield return (int)(unchecked(h1 + (ulong)i * h2) % (ulong)size);
        }
    }
}
