using Xunit;

namespace Dojo.Tests;

public class HuffmanTests
{
    [Fact]
    public void Lengths_and_canonical_codes()
    {
        var frequencies = new long[256];
        (frequencies['a'], frequencies['b'], frequencies['c'], frequencies['d']) = (5, 2, 1, 1);
        var lengths = Huffman.CodeLengths(frequencies);
        Assert.Equal([1, 2, 3, 3], "abcd".Select(letter => lengths[letter]));
        var codes = Huffman.CanonicalCodes(lengths);
        Assert.Equal([0b0L, 0b10, 0b110, 0b111], "abcd".Select(letter => codes[letter]));
    }

    [Fact]
    public void Bits_are_packed_most_significant_first()
    {
        var archive = Huffman.Encode([0, 0, 1]);
        Assert.Equal(3, archive.BitCount);
        Assert.Equal([0b0010_0000], archive.Bits);
    }

    [Fact]
    public void A_round_trip()
    {
        var text = "abracadabra, said the wizard 🧙"u8.ToArray();
        Assert.Equal(text, Huffman.Decode(Huffman.Encode(text)));
    }
}
