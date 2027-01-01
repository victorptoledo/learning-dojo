using Xunit;

namespace Dojo.Tests;

public class HuffmanGradingTests
{
    private static readonly byte[] Sample = "aaaabbc"u8.ToArray();
    private static readonly byte[] SampleBlob = [2, 97, 1, 98, 2, 99, 2, 0, 0, 0, 7, 0x0A, 0xC0];
    private static readonly byte[] AllBytes = [.. Enumerable.Range(0, 256).Select(i => (byte)i)];

    /// <summary>The weighted length of any Huffman code: the sum of every merge.</summary>
    private static long OptimalCost(IEnumerable<int> weights)
    {
        var heap = new PriorityQueue<long, long>(weights.Select(n => ((long)n, (long)n)));
        var cost = 0L;
        while (heap.Count > 1)
        {
            var merged = heap.Dequeue() + heap.Dequeue();
            cost += merged;
            heap.Enqueue(merged, merged);
        }
        return cost;
    }

    [Fact]
    public void Frequencies_and_entropy()
    {
        Assert.Equal(new Dictionary<byte, int> { [97] = 4, [98] = 2, [99] = 1 }, Huffman.Frequencies(Sample));
        Assert.Empty(Huffman.Frequencies([]));
        Assert.Equal(0, Huffman.Entropy([]));
        Assert.Equal(0, Huffman.Entropy("aaaa"u8.ToArray()), 1e-12);
        Assert.Equal(8, Huffman.Entropy(AllBytes), 1e-9);
        Assert.Equal(1, Huffman.Entropy("aabb"u8.ToArray()), 1e-9);
        Assert.Equal(1.3787834934861753, Huffman.Entropy(Sample), 1e-9);
    }

    [Fact]
    public void Code_lengths_are_optimal()
    {
        var random = new Random(7);
        for (var round = 0; round < 30; round++)
        {
            var frequencies = new Dictionary<byte, int>();
            var size = random.Next(2, 41);
            while (frequencies.Count < size)
            {
                frequencies[(byte)random.Next(256)] = random.Next(1, 1001);
            }
            var lengths = Huffman.CodeLengths(frequencies);
            Assert.Equal(frequencies.Keys.Order(), lengths.Keys.Order());
            Assert.Equal(OptimalCost(frequencies.Values), lengths.Sum(entry => (long)frequencies[entry.Key] * entry.Value));
            Assert.Equal(1, lengths.Values.Sum(length => Math.Pow(2, -length)), 1e-9);
        }
    }

    [Fact]
    public void Single_symbol_and_empty()
    {
        var single = Assert.Single(Huffman.CodeLengths(new Dictionary<byte, int> { [65] = 10 }));
        Assert.Equal((65, 1), (single.Key, single.Value));
        Assert.Empty(Huffman.CodeLengths(new Dictionary<byte, int>()));
    }

    [Fact]
    public void Canonical_codes_go_by_length_then_by_symbol() =>
        Assert.Equal(
            new Dictionary<byte, string> { [2] = "00", [5] = "01", [7] = "10", [1] = "110", [9] = "111" },
            Huffman.CanonicalCodes(new Dictionary<byte, int> { [5] = 2, [1] = 3, [9] = 3, [2] = 2, [7] = 2 }));

    [Fact]
    public void No_code_is_the_start_of_another()
    {
        var frequencies = Enumerable.Range(0, 30).ToDictionary(s => (byte)s, s => s + 1);
        var words = Huffman.CanonicalCodes(Huffman.CodeLengths(frequencies)).Values.Order(StringComparer.Ordinal).ToList();
        Assert.Equal(30, words.Count);
        foreach (var (before, after) in words.Zip(words.Skip(1)))
        {
            Assert.False(after.StartsWith(before, StringComparison.Ordinal), $"{before} starts {after}");
        }
    }

    [Fact]
    public void Encode_writes_the_documented_format()
    {
        Assert.Equal(SampleBlob, Huffman.Encode(Sample));
        Assert.Empty(Huffman.Encode([]));
        Assert.Equal<byte>([0, 122, 1, 0, 0, 0, 3, 0], Huffman.Encode("zzz"u8.ToArray()));
    }

    [Fact]
    public void Decode_inverts_encode()
    {
        Assert.Equal(Sample, Huffman.Decode(SampleBlob));
        Assert.Empty(Huffman.Decode([]));
        var random = new Random(42);
        byte[] alphabet = [.. "etaoin shrdlu\n\0"u8, 0xFF];
        foreach (var size in new[] { 1, 2, 10, 1000, 5000 })
        {
            var data = random.GetItems(alphabet, size);
            Assert.Equal(data, Huffman.Decode(Huffman.Encode(data)));
        }
        Assert.Equal(AllBytes, Huffman.Decode(Huffman.Encode(AllBytes)));
    }

    [Fact]
    public void Compression_tracks_entropy()
    {
        var text = Enumerable.Repeat("it was the best of times, it was the worst of times, "u8.ToArray(), 40)
            .SelectMany(part => part).ToArray();
        var blob = Huffman.Encode(text);
        var payloadBits = (blob.Length - (1 + 2 * text.Distinct().Count() + 4)) * 8;
        var h = Huffman.Entropy(text);
        Assert.True(h * text.Length <= payloadBits, "no code can beat the entropy");
        Assert.True(payloadBits < (h + 1) * text.Length + 8, "a Huffman code stays within one bit per symbol");
        Assert.True(blob.Length < text.Length * 0.6);
    }

    [Fact]
    public void Decode_rejects_damage()
    {
        byte[][] damaged =
        [
            SampleBlob[..5],
            SampleBlob[..^1],
            [1, 97, 1, 97, 1, 0, 0, 0, 1, 0],
            [1, 97, 1, 98, 0, 0, 0, 0, 1, 0],
        ];
        Assert.All(damaged, blob => Assert.Throws<InvalidDataException>(() => Huffman.Decode(blob)));
    }
}
