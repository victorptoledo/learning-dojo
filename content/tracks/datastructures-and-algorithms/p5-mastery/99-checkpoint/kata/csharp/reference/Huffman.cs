namespace Dojo;

/// <summary>A byte compressor with canonical Huffman codes.</summary>
public static class Huffman
{
    public const int Symbols = 256;
    public const int MaxLength = 62;

    /// <summary>The Huffman code length of each byte value, 0 for the unused ones.</summary>
    public static int[] CodeLengths(IReadOnlyList<long> frequencies)
    {
        ArgumentNullException.ThrowIfNull(frequencies);
        if (frequencies.Count != Symbols || frequencies.Any(frequency => frequency < 0))
        {
            throw new ArgumentException("need 256 frequencies, none below 0", nameof(frequencies));
        }
        var trees = new PriorityQueue<List<int>, (long Weight, int Smallest)>();
        for (var symbol = 0; symbol < Symbols; symbol++)
        {
            if (frequencies[symbol] > 0)
            {
                trees.Enqueue([symbol], (frequencies[symbol], symbol));
            }
        }
        var lengths = new int[Symbols];
        if (trees.Count == 1)
        {
            lengths[trees.Peek()[0]] = 1;
        }
        while (trees.TryDequeue(out var a, out var first) && trees.TryDequeue(out var b, out var second))
        {
            List<int> merged = [.. a, .. b];
            merged.ForEach(symbol => lengths[symbol]++);
            var weight = checked(first.Weight + second.Weight);
            trees.Enqueue(merged, (weight, Math.Min(first.Smallest, second.Smallest)));
        }
        return lengths;
    }

    /// <summary>The canonical code of each byte value, 0 for the unused ones.</summary>
    public static long[] CanonicalCodes(IReadOnlyList<int> lengths)
    {
        ArgumentNullException.ThrowIfNull(lengths);
        if (lengths.Count != Symbols || lengths.Any(length => length is < 0 or > MaxLength))
        {
            throw new ArgumentException($"need 256 lengths from 0 to {MaxLength}", nameof(lengths));
        }
        var codes = new long[Symbols];
        var (code, previous) = (0L, 0);
        foreach (var symbol in SortedSymbols(lengths))
        {
            var length = lengths[symbol];
            code <<= length - previous;
            if (code >> length != 0)
            {
                throw new ArgumentException("the lengths do not fit in a prefix code", nameof(lengths));
            }
            codes[symbol] = code++;
            previous = length;
        }
        return codes;
    }

    /// <summary>Compresses bytes into an archive.</summary>
    public static Archive Encode(byte[] data)
    {
        ArgumentNullException.ThrowIfNull(data);
        var frequencies = new long[Symbols];
        foreach (var symbol in data)
        {
            frequencies[symbol]++;
        }
        var lengths = CodeLengths(frequencies);
        var codes = CanonicalCodes(lengths);
        var bitCount = frequencies.Zip(lengths, (frequency, length) => frequency * length).Sum();
        var bits = new byte[(bitCount + 7) / 8];
        var position = 0;
        var (pending, count) = (0UL, 0); // the last bits, which do not fill a byte yet
        foreach (var symbol in data)
        {
            for (var left = lengths[symbol]; left > 0;)
            {
                var take = Math.Min(left, 32); // in pieces, so that the pending bits fit
                left -= take;
                pending = (pending << take) | ((ulong)(codes[symbol] >> left) & ((1UL << take) - 1));
                count += take;
                while (count >= 8)
                {
                    count -= 8;
                    bits[position++] = (byte)(pending >> count);
                }
            }
        }
        if (count > 0)
        {
            bits[position] = (byte)(pending << (8 - count));
        }
        return new Archive([.. lengths], bitCount, [.. bits]);
    }

    /// <summary>Restores the bytes of an archive; a damaged archive throws an ArgumentException.</summary>
    public static byte[] Decode(Archive archive)
    {
        ArgumentNullException.ThrowIfNull(archive);
        CanonicalCodes(archive.Lengths); // refuses lengths that are not a prefix code
        if (archive.BitCount < 0 || archive.BitCount > 8L * archive.Bits.Length)
        {
            throw new ArgumentException($"{archive.BitCount} bits in {archive.Bits.Length} bytes", nameof(archive));
        }
        // per length: the first canonical code, and the symbols of this length in order
        var symbols = Enumerable.Range(0, archive.Lengths.Max() + 1)
            .Select(length => SortedSymbols(archive.Lengths).Where(s => archive.Lengths[s] == length).ToArray())
            .ToArray();
        var first = new long[symbols.Length];
        for (var i = 1; i < first.Length; i++)
        {
            first[i] = (first[i - 1] + symbols[i - 1].Length) * 2;
        }
        // ... then, for each bit:
        var bits = archive.Bits.AsSpan();
        var data = new List<byte>();
        var (code, length) = (0L, 0);
        for (var i = 0L; i < archive.BitCount; i++)
        {
            length++;
            if (length == first.Length)
            {
                throw new ArgumentException("bits that match no code", nameof(archive));
            }
            code = (code << 1) | (long)((bits[(int)(i >> 3)] >> (int)(7 - (i & 7))) & 1);
            var index = code - first[length];
            if (index < symbols[length].Length)
            {
                data.Add((byte)symbols[length][index]);
                (code, length) = (0, 0);
            }
        }
        if (length > 0)
        {
            throw new ArgumentException("the bits end in the middle of a code", nameof(archive));
        }
        return [.. data];
    }

    /// <summary>The byte values that are used, by code length and then by value.</summary>
    private static IEnumerable<int> SortedSymbols(IReadOnlyList<int> lengths) =>
        Enumerable.Range(0, Symbols).Where(symbol => lengths[symbol] > 0).OrderBy(symbol => lengths[symbol]);
}
