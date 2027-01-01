using System.Buffers.Binary;
using System.Text;

namespace Dojo;

/// <summary>Canonical Huffman coding for bytes. See README.md.</summary>
public static class Huffman
{
    public static IReadOnlyDictionary<byte, int> Frequencies(byte[] data)
    {
        return data.CountBy(symbol => symbol).ToDictionary();
    }

    public static double Entropy(byte[] data)
    {
        return Frequencies(data).Values
            .Select(count => (double)count / data.Length)
            .Sum(p => -p * Math.Log2(p));
    }

    public static IReadOnlyDictionary<byte, int> CodeLengths(IReadOnlyDictionary<byte, int> frequencies)
    {
        if (frequencies.Count == 1)
        {
            return frequencies.ToDictionary(entry => entry.Key, _ => 1);
        }
        var lengths = frequencies.ToDictionary(entry => entry.Key, _ => 0);
        var heap = new PriorityQueue<byte[], long>();
        foreach (var (symbol, count) in frequencies)
        {
            heap.Enqueue([symbol], count);
        }
        while (heap.TryDequeue(out var first, out var light) && heap.TryDequeue(out var second, out var next))
        {
            byte[] merged = [.. first, .. second];
            foreach (var symbol in merged)
            {
                lengths[symbol]++;
            }
            heap.Enqueue(merged, light + next);
        }
        return lengths;
    }

    public static IReadOnlyDictionary<byte, string> CanonicalCodes(IReadOnlyDictionary<byte, int> lengths)
    {
        var codes = new Dictionary<byte, string>();
        var code = 0;
        var previous = 0;
        foreach (var (symbol, length) in lengths.OrderBy(entry => entry.Value).ThenBy(entry => entry.Key))
        {
            code <<= length - previous;
            codes[symbol] = code.ToString("b").PadLeft(length, '0');
            code++;
            previous = length;
        }
        return codes;
    }

    public static byte[] Encode(byte[] data)
    {
        if (data.Length == 0)
        {
            return [];
        }
        var lengths = CodeLengths(Frequencies(data));
        var codes = CanonicalCodes(lengths);
        var output = new List<byte> { (byte)(lengths.Count - 1) };
        foreach (var (symbol, length) in lengths.OrderBy(entry => entry.Key))
        {
            output.AddRange([symbol, (byte)length]);
        }
        var size = new byte[4];
        BinaryPrimitives.WriteInt32BigEndian(size, data.Length);
        output.AddRange(size);
        var used = 0;
        foreach (var bit in data.SelectMany(symbol => codes[symbol]))
        {
            if (used % 8 == 0)
            {
                output.Add(0);
            }
            if (bit == '1')
            {
                output[^1] |= (byte)(0x80 >> used % 8);
            }
            used++;
        }
        return [.. output];
    }

    public static byte[] Decode(byte[] blob)
    {
        if (blob.Length == 0)
        {
            return [];
        }
        var header = 1 + 2 * (blob[0] + 1);
        if (blob.Length < header + 4)
        {
            throw new InvalidDataException("truncated header");
        }
        var lengths = ReadTable(blob.AsSpan(1, header - 1));
        var size = BinaryPrimitives.ReadUInt32BigEndian(blob.AsSpan(header));
        // turn the table around: from the bits of a code to its symbol
        var symbols = CanonicalCodes(lengths).ToDictionary(entry => entry.Value, entry => entry.Key);
        var output = new List<byte>();
        var bits = new StringBuilder();
        foreach (var octet in blob.Skip(header + 4))
        {
            for (var mask = 0x80; mask > 0; mask >>= 1)
            {
                bits.Append((octet & mask) == 0 ? '0' : '1');
                if (!symbols.TryGetValue(bits.ToString(), out var symbol))
                {
                    continue;
                }
                output.Add(symbol);
                bits.Clear();
                if (output.Count == size)
                {
                    return [.. output];   // what is left is padding
                }
            }
        }
        throw new InvalidDataException("truncated data");
    }

    private static Dictionary<byte, int> ReadTable(ReadOnlySpan<byte> table)
    {
        var lengths = new Dictionary<byte, int>();
        for (var i = 0; i < table.Length; i += 2)
        {
            if (table[i + 1] == 0 || !lengths.TryAdd(table[i], table[i + 1]))
            {
                throw new InvalidDataException("bad code table");
            }
        }
        return lengths;
    }
}
