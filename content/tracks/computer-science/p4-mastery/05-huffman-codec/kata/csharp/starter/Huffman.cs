namespace Dojo;

/// <summary>Canonical Huffman coding for bytes. See README.md.</summary>
public static class Huffman
{
    public static IReadOnlyDictionary<byte, int> Frequencies(byte[] data)
    {
        return new Dictionary<byte, int>();
    }

    public static double Entropy(byte[] data)
    {
        return 8;
    }

    public static IReadOnlyDictionary<byte, int> CodeLengths(IReadOnlyDictionary<byte, int> frequencies)
    {
        return frequencies.ToDictionary(entry => entry.Key, _ => 8);
    }

    public static IReadOnlyDictionary<byte, string> CanonicalCodes(IReadOnlyDictionary<byte, int> lengths)
    {
        return lengths.ToDictionary(entry => entry.Key, entry => entry.Key.ToString("b8"));
    }

    public static byte[] Encode(byte[] data)
    {
        return [.. data];
    }

    public static byte[] Decode(byte[] blob)
    {
        return [.. blob];
    }
}
