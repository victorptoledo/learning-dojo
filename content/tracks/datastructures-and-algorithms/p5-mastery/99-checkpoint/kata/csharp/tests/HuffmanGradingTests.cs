using System.Collections.Immutable;
using Xunit;

namespace Dojo.Tests;

public class HuffmanGradingTests
{
    private const double Seconds = 6;

    /// <summary>256 numbers, all 0 except these.</summary>
    private static T[] Table<T>(params IEnumerable<(int Symbol, T Value)> entries)
    {
        var values = new T[256];
        foreach (var (symbol, value) in entries)
        {
            values[symbol] = value;
        }
        return values;
    }

    /// <summary>Huffman by sorting every tree, by weight and smallest symbol, before every merge.</summary>
    private static int[] SlowLengths(long[] frequencies)
    {
        var lengths = new int[256];
        var trees = frequencies.Select((weight, symbol) => (Weight: weight, Symbols: new[] { symbol }))
            .Where(tree => tree.Weight > 0)
            .ToList();
        if (trees.Count == 1)
        {
            lengths[trees[0].Symbols[0]] = 1;
        }
        while (trees.Count > 1)
        {
            trees = [.. trees.OrderBy(tree => tree.Weight).ThenBy(tree => tree.Symbols.Min())];
            int[] symbols = [.. trees[0].Symbols, .. trees[1].Symbols];
            Array.ForEach(symbols, symbol => lengths[symbol]++);
            trees = [.. trees.Skip(2), (trees[0].Weight + trees[1].Weight, symbols)];
        }
        return lengths;
    }

    private static long[] RandomFrequencies(Random random) =>
        Table(Enumerable.Range(0, random.Next(1, random.Next(2) == 0 ? 7 : 257))
            .Select(_ => (random.Next(256), (long)random.Next(1, random.Next(2) == 0 ? 5 : 1_001))));

    /// <summary>The code of each used symbol, as text.</summary>
    private static string[] Words(int[] lengths)
    {
        var codes = Huffman.CanonicalCodes(lengths);
        return
        [
            .. Enumerable.Range(0, 256)
                .Where(symbol => lengths[symbol] > 0)
                .Select(symbol => Convert.ToString(codes[symbol], 2).PadLeft(lengths[symbol], '0')),
        ];
    }

    [Fact]
    public void Lengths_match_a_slow_huffman_with_the_same_tie_rule()
    {
        var random = new Random(1);
        for (var round = 0; round < 200; round++)
        {
            var frequencies = RandomFrequencies(random);
            Assert.Equal(SlowLengths(frequencies), Huffman.CodeLengths(frequencies));
        }
        Assert.All(Huffman.CodeLengths([.. Enumerable.Repeat(7L, 256)]), length => Assert.Equal(8, length));
        Assert.All(Huffman.CodeLengths(new long[256]), length => Assert.Equal(0, length));
    }

    [Fact]
    public void Ties_go_to_the_tree_with_the_smallest_symbol()
    {
        // 10 and 20 merge first
        Assert.Equal(Table((10, 2), (20, 2), (30, 1)), Huffman.CodeLengths(Table((10, 1L), (20, 1L), (30, 1L))));
        // then {10, 20} weighs as much as 40, and holds a smaller symbol
        var frequencies = Table((10, 1L), (20, 1L), (30, 1L), (40, 2L));
        Assert.Equal(SlowLengths(frequencies), Huffman.CodeLengths(frequencies));
    }

    [Fact]
    public void Canonical_codes_follow_length_then_symbol()
    {
        // the example of RFC 1951, for the letters A to H
        var lengths = Table(new[] { 3, 3, 3, 3, 3, 2, 4, 4 }.Select((length, i) => ('A' + i, length)));
        Assert.Equal(["010", "011", "100", "101", "110", "00", "1110", "1111"], Words(lengths));
        Assert.Equal(0, Huffman.CanonicalCodes(lengths)['Z']);
    }

    [Fact]
    public void Canonical_codes_are_prefix_free()
    {
        var random = new Random(2);
        for (var round = 0; round < 100; round++)
        {
            string[] words = [.. Words(Huffman.CodeLengths(RandomFrequencies(random))).Order(StringComparer.Ordinal)];
            // sorted, a prefix would come right before a longer code
            Assert.All(words.Zip(words.Skip(1)), pair => Assert.False(pair.Second.StartsWith(pair.First, StringComparison.Ordinal)));
        }
    }

    [Fact]
    public void Bad_tables_are_refused()
    {
        Assert.Equal(0, Huffman.CanonicalCodes(Table((5, 3)))[5]); // an incomplete code is allowed
        Assert.ThrowsAny<ArgumentException>(() => Huffman.CanonicalCodes(Table((1, 1), (2, 1), (3, 1))));
        Assert.ThrowsAny<ArgumentException>(() => Huffman.CanonicalCodes(Table((0, 63))));
        Assert.ThrowsAny<ArgumentException>(() => Huffman.CanonicalCodes(Table((0, -1))));
        Assert.ThrowsAny<ArgumentException>(() => Huffman.CanonicalCodes(new int[255]));
        Assert.ThrowsAny<ArgumentException>(() => Huffman.CodeLengths(new long[257]));
        Assert.ThrowsAny<ArgumentException>(() => Huffman.CodeLengths(Table((3, -2L))));
        Assert.ThrowsAny<ArgumentException>(() => Huffman.CodeLengths(null!));
    }

    [Fact]
    public void Round_trips_with_an_optimal_number_of_bits()
    {
        var random = new Random(3);
        for (var round = 0; round < 300; round++)
        {
            var alphabet = random.Next(1, round % 2 == 0 ? 4 : 257);
            byte[] data =
                [.. Enumerable.Range(0, random.Next(300)).Select(_ => (byte)(255 - random.Next(alphabet) * (256 / alphabet)))];
            var frequencies = Table(data.CountBy(symbol => symbol).Select(pair => ((int)pair.Key, (long)pair.Value)));
            var optimal = frequencies.Zip(SlowLengths(frequencies), (frequency, length) => frequency * length).Sum();
            var archive = Huffman.Encode(data);
            Assert.Equal(optimal, archive.BitCount);
            Assert.Equal((optimal + 7) / 8, archive.Bits.Length);
            Assert.Equal(data, Huffman.Decode(archive));
        }
    }

    [Fact]
    public void Edge_inputs()
    {
        var empty = Huffman.Encode([]);
        Assert.Equal(0, empty.BitCount);
        Assert.Empty(empty.Bits);
        Assert.Empty(Huffman.Decode(empty));

        byte[] same = [.. Enumerable.Repeat((byte)0xE9, 1_001)];
        var one = Huffman.Encode(same);
        Assert.Equal(1_001, one.BitCount);
        Assert.Equal(1, one.Lengths[0xE9]);
        Assert.Equal(same, Huffman.Decode(one));

        byte[] everything = [.. Enumerable.Range(0, 768).Select(i => (byte)i)];
        Assert.Equal(everything, Huffman.Decode(Huffman.Encode(everything)));
        Assert.Equal([0b0110_0000], Huffman.Encode([1, 2, 2]).Bits); // the padding bits are zero
    }

    [Fact]
    public void Deep_trees_from_fibonacci_frequencies()
    {
        List<long> fibonacci = [1, 1];
        while (fibonacci.Count < 45)
        {
            fibonacci.Add(fibonacci[^1] + fibonacci[^2]);
        }
        var frequencies = Table(fibonacci.Select((frequency, symbol) => (symbol, frequency)));
        var lengths = Huffman.CodeLengths(frequencies);
        Assert.Equal(SlowLengths(frequencies), lengths);
        Assert.Equal(44, lengths[0]);
        Assert.Equal(1, lengths[44]);
        Assert.Equal((1L << 44) - 1, Huffman.CanonicalCodes(lengths).Max());
    }

    [Fact]
    public void Codes_longer_than_32_bits_are_read()
    {
        var lengths = Table(Enumerable.Range(0, 40).Select(symbol => (symbol, symbol + 1)));
        // the code of 39 is thirty-nine 1s and a 0
        var archive = new Archive([.. lengths], 80, [255, 255, 255, 255, 254, 255, 255, 255, 255, 254]);
        Assert.Equal([39, 39], Huffman.Decode(archive));
    }

    [Fact]
    public void Damaged_archives_are_refused()
    {
        byte[] data = [5, 5, 5, 9, 9, 7];
        var good = Huffman.Encode(data);
        Assert.Equal(data, Huffman.Decode(good));
        ImmutableArray<int> single = [.. Table((65, 1))];
        Assert.Equal([65, 65], Huffman.Decode(new Archive(single, 2, [0])));
        Archive[] damaged =
        [
            good with { BitCount = 8 * good.Bits.Length + 1 },
            good with { BitCount = -1 },
            good with { BitCount = good.BitCount - 1 }, // cuts the 2-bit code of 7
            good with { Lengths = [.. new int[255]] },
            good with { Lengths = good.Lengths.SetItem(100, 1) }, // too many short codes
            new Archive(single, 2, [0b0100_0000]), // the only code is 0
            new Archive([.. new int[256]], 1, [0]),
        ];
        Assert.All(damaged, archive => Assert.ThrowsAny<ArgumentException>(() => Huffman.Decode(archive)));
    }

    // ---- scale ----

    [Fact]
    public void Twenty_megabytes_each_way()
    {
        var random = new Random(4);
        byte[] sample =
        [
            .. Enumerable.Range(0, 1_000).Select(i => (byte)(
                i < 500 ? 'e' : i < 750 ? 't' : i < 900 ? random.Next('a', 'z' + 1) : random.Next(256))),
        ];
        var data = random.GetItems(sample, 20 * 1024 * 1024);
        Archive? archive = null;
        Limit.Within(Seconds, () => archive = Huffman.Encode(data));
        Assert.True(archive!.BitCount < 4L * data.Length, "the skewed data compresses to less than half");
        Limit.Within(Seconds, () => Assert.True(Huffman.Decode(archive).AsSpan().SequenceEqual(data)));
    }
}
