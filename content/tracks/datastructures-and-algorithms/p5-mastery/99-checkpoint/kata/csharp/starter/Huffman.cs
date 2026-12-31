namespace Dojo;

/// <summary>A byte compressor with canonical Huffman codes.</summary>
public static class Huffman
{
    public const int Symbols = 256;
    public const int MaxLength = 62;

    /// <summary>The Huffman code length of each byte value, 0 for the unused ones.</summary>
    public static int[] CodeLengths(IReadOnlyList<long> frequencies)
    {
        throw new NotImplementedException("todo code lengths");
    }

    /// <summary>The canonical code of each byte value, 0 for the unused ones.</summary>
    public static long[] CanonicalCodes(IReadOnlyList<int> lengths)
    {
        throw new NotImplementedException("todo canonical codes");
    }

    /// <summary>Compresses bytes into an archive.</summary>
    public static Archive Encode(byte[] data)
    {
        throw new NotImplementedException("todo encode");
    }

    /// <summary>Restores the bytes of an archive; a damaged archive throws an ArgumentException.</summary>
    public static byte[] Decode(Archive archive)
    {
        throw new NotImplementedException("todo decode");
    }
}
