using Xunit;

namespace Dojo.Tests;

public class HuffmanTests
{
    [Fact]
    public void Frequencies_counts_bytes() =>
        Assert.Equal(new Dictionary<byte, int> { [97] = 2, [98] = 1, [99] = 1 }, Huffman.Frequencies("abca"u8.ToArray()));

    [Fact]
    public void Canonical_codes_for_three_symbols() =>
        Assert.Equal(
            new Dictionary<byte, string> { [97] = "0", [98] = "10", [99] = "11" },
            Huffman.CanonicalCodes(new Dictionary<byte, int> { [97] = 1, [98] = 2, [99] = 2 }));

    [Fact]
    public void Round_trip()
    {
        var data = "hello, huffman"u8.ToArray();
        Assert.Equal(data, Huffman.Decode(Huffman.Encode(data)));
    }
}
