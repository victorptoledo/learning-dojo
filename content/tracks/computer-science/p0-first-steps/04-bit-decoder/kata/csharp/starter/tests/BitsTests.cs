using Xunit;

namespace Dojo.Tests;

public class BitsTests
{
    [Fact]
    public void Minus_five_in_eight_bits()
    {
        Assert.Equal("11111011", Bits.EncodeTwos(-5, 8));
        Assert.Equal(-5, Bits.DecodeTwos("1111_1011"));
    }

    [Fact]
    public void Pi_as_a_float()
    {
        var pi = Bits.DecodeF32(0x40490FDB);
        Assert.Equal((0, 128, 1, FloatKind.Normal), (pi.Sign, pi.BiasedExponent, pi.Exponent, pi.Kind));
        Assert.Equal(3.1415927, pi.Value, 1e-6);
    }

    [Fact]
    public void The_euro_sign_takes_three_bytes() =>
        Assert.Equal<byte>([0xE2, 0x82, 0xAC], Bits.Utf8Encode(0x20AC));
}
