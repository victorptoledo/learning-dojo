using System.Text;
using Xunit;

namespace Dojo.Tests;

public class BitsGradingTests
{
    private static byte[] Hex(string bytes) => Convert.FromHexString(bytes.Replace(" ", ""));

    [Theory]
    [InlineData(5, 8, "00000101")]
    [InlineData(-1, 8, "11111111")]
    [InlineData(-128, 8, "10000000")]
    [InlineData(127, 8, "01111111")]
    [InlineData(0, 1, "0")]
    [InlineData(-1, 1, "1")]
    [InlineData(-2, 16, "1111111111111110")]
    public void EncodeTwos_writes_the_pattern(long value, int width, string bits) =>
        Assert.Equal(bits, Bits.EncodeTwos(value, width));

    [Theory]
    [InlineData(128, 8)]
    [InlineData(-129, 8)]
    [InlineData(1, 1)]
    [InlineData(2147483648, 32)]
    [InlineData(0, 0)]
    [InlineData(0, 65)]
    public void EncodeTwos_rejects_what_does_not_fit(long value, int width) =>
        Assert.Throws<ArgumentOutOfRangeException>(() => Bits.EncodeTwos(value, width));

    [Theory]
    [InlineData("0", 0)]
    [InlineData("1", -1)]
    [InlineData("01111111", 127)]
    [InlineData("10000000", -128)]
    [InlineData("1000_0000_0000_0000_0000_0000_0000_0000", -2147483648)]
    public void DecodeTwos_reads_the_pattern(string bits, long value) => Assert.Equal(value, Bits.DecodeTwos(bits));

    [Theory]
    [InlineData("")]
    [InlineData("_")]
    [InlineData("102")]
    [InlineData("0b101")]
    [InlineData(" 1")]
    [InlineData("00000000000000000000000000000000000000000000000000000000000000001")]
    public void DecodeTwos_rejects_garbage(string bits) =>
        Assert.Throws<FormatException>(() => Bits.DecodeTwos(bits));

    [Fact]
    public void Twos_complement_survives_a_round_trip()
    {
        var random = new Random(7);
        for (var round = 0; round < 500; round++)
        {
            var width = random.Next(2, 65);
            var value = random.NextInt64(long.MinValue, long.MaxValue) >> 64 - width;
            var bits = Bits.EncodeTwos(value, width);
            Assert.Equal(width, bits.Length);
            Assert.Equal(value, Bits.DecodeTwos(bits));
            Assert.Equal((ulong)value & ulong.MaxValue >> 64 - width, Convert.ToUInt64(bits, 2));
        }
    }

    [Fact]
    public void The_whole_long_fits_in_64_bits()
    {
        Assert.Equal("1" + new string('0', 63), Bits.EncodeTwos(long.MinValue, 64));
        Assert.Equal(long.MaxValue, Bits.DecodeTwos("0" + new string('1', 63)));
        Assert.Equal(long.MinValue, Bits.Wrap(long.MinValue, 64));
    }

    [Theory]
    [InlineData(2147483648, 32, -2147483648)]
    [InlineData(255, 8, -1)]
    [InlineData(256, 8, 0)]
    [InlineData(3000000000, 32, -1294967296)]
    [InlineData(-129, 8, 127)]
    [InlineData(42, 32, 42)]
    [InlineData(1, 1, -1)]
    public void Wrap_matches_the_overflow_of_a_fixed_width(long value, int width, long wrapped) =>
        Assert.Equal(wrapped, Bits.Wrap(value, width));

    [Fact]
    public void DecodeF32_splits_normal_numbers()
    {
        Assert.Equal(new Float32(0, 127, 0, FloatKind.Normal, 0, 1.0), Bits.DecodeF32(0x3F800000));
        Assert.Equal(new Float32(0, 123, 0x4CCCCD, FloatKind.Normal, -4, 0.1f), Bits.DecodeF32(0x3DCCCCCD));
        Assert.Equal(new Float32(1, 128, 0x490FDB, FloatKind.Normal, 1, -MathF.PI), Bits.DecodeF32(0xC0490FDB));
    }

    [Fact]
    public void DecodeF32_keeps_the_sign_of_zero()
    {
        Assert.Equal(new Float32(0, 0, 0, FloatKind.Zero, null, 0.0), Bits.DecodeF32(0));
        var negative = Bits.DecodeF32(0x80000000);
        Assert.Equal((1, FloatKind.Zero), (negative.Sign, negative.Kind));
        Assert.True(negative.Value == 0 && double.IsNegative(negative.Value), "0x80000000 is negative zero");
    }

    [Fact]
    public void DecodeF32_reads_subnormals()
    {
        Assert.Equal(new Float32(0, 0, 1, FloatKind.Subnormal, -126, float.Epsilon), Bits.DecodeF32(1));
        Assert.Equal(
            new Float32(0, 0, 0x7FFFFF, FloatKind.Subnormal, -126, BitConverter.UInt32BitsToSingle(0x7FFFFF)),
            Bits.DecodeF32(0x7FFFFF));
        Assert.Equal(new Float32(0, 1, 0, FloatKind.Normal, -126, Math.Pow(2, -126)), Bits.DecodeF32(0x800000));
    }

    [Fact]
    public void DecodeF32_knows_infinities_and_NaN()
    {
        Assert.Equal(new Float32(0, 255, 0, FloatKind.Infinity, null, double.PositiveInfinity), Bits.DecodeF32(0x7F800000));
        Assert.Equal(double.NegativeInfinity, Bits.DecodeF32(0xFF800000).Value);
        foreach (var word in new[] { 0x7FC00000u, 0x7F800001u, 0xFFFFFFFFu })
        {
            var nan = Bits.DecodeF32(word);
            Assert.Equal(FloatKind.NaN, nan.Kind);
            Assert.Null(nan.Exponent);
            Assert.True(double.IsNaN(nan.Value));
        }
    }

    [Fact]
    public void DecodeF32_matches_the_hardware_for_random_words()
    {
        var random = new Random(32);
        for (var round = 0; round < 3000; round++)
        {
            var word = (uint)random.NextInt64(1L << 32);
            var decoded = Bits.DecodeF32(word);
            Assert.Equal(word, (uint)decoded.Sign << 31 | (uint)decoded.BiasedExponent << 23 | (uint)decoded.Fraction);
            Assert.Equal((double)BitConverter.UInt32BitsToSingle(word), decoded.Value);
        }
    }

    [Theory]
    [InlineData(0x41, "41")]
    [InlineData(0, "00")]
    [InlineData(0xE9, "C3 A9")]
    [InlineData(0x7FF, "DF BF")]
    [InlineData(0x800, "E0 A0 80")]
    [InlineData(0xFFFF, "EF BF BF")]
    [InlineData(0x1F600, "F0 9F 98 80")]
    [InlineData(0x10FFFF, "F4 8F BF BF")]
    public void Utf8Encode_uses_one_to_four_bytes(int codePoint, string bytes) =>
        Assert.Equal(Hex(bytes), Bits.Utf8Encode(codePoint));

    [Theory]
    [InlineData(-1)]
    [InlineData(0x110000)]
    [InlineData(0xD800)]
    [InlineData(0xDFFF)]
    public void Utf8Encode_rejects_what_is_not_a_scalar_value(int codePoint) =>
        Assert.Throws<ArgumentOutOfRangeException>(() => Bits.Utf8Encode(codePoint));

    [Fact]
    public void Utf8_matches_the_library_in_both_directions()
    {
        var random = new Random(8);
        int[] limits = [0x80, 0x800, 0xD800, 0x110000];
        for (var round = 0; round < 2000; round++)
        {
            var codePoint = random.Next(limits[round % 4]);
            if (codePoint is >= 0xD800 and <= 0xDFFF)
            {
                continue;
            }
            var expected = Encoding.UTF8.GetBytes(char.ConvertFromUtf32(codePoint));
            Assert.Equal(expected, Bits.Utf8Encode(codePoint));
            Assert.Equal(codePoint, Assert.Single(Bits.Utf8Decode(expected)));
        }
    }

    [Fact]
    public void Utf8Decode_reads_a_mixed_string()
    {
        const string text = "José paid 5 € 😀";
        Assert.Equal(text.EnumerateRunes().Select(rune => rune.Value), Bits.Utf8Decode(Encoding.UTF8.GetBytes(text)));
        Assert.Empty(Bits.Utf8Decode([]));
    }

    [Theory]
    [InlineData("80", 0)]           // a continuation byte without a lead
    [InlineData("C3", 0)]           // truncated
    [InlineData("E2 82", 0)]        // truncated
    [InlineData("C3 41", 1)]        // a bad continuation
    [InlineData("E2 82 41", 2)]     // a bad second continuation
    [InlineData("C0 80", 0)]        // an overlong NUL
    [InlineData("E0 80 AF", 0)]     // an overlong slash
    [InlineData("F0 80 80 80", 0)]  // overlong in four bytes
    [InlineData("ED A0 80", 0)]     // a surrogate
    [InlineData("F4 90 80 80", 0)]  // above U+10FFFF
    [InlineData("FF", 0)]           // never valid
    public void Utf8Decode_reports_the_offset_of_malformed_input(string bytes, int offset)
    {
        var error = Assert.Throws<MalformedUtf8Exception>(() => Bits.Utf8Decode(Hex("6F 6B " + bytes)));
        Assert.Equal(2 + offset, error.Offset);
    }

    [Fact]
    public void Structure_no_shortcuts_in_the_solution()
    {
        string[] shortcuts =
        [
            @"\bBitConverter\b", @"\bBinaryPrimitives\b", @"\bMemoryMarshal\b", @"\bUnsafe\b", @"\bunsafe\b", @"\bEncoding\b",
            @"\bRune\b", @"\bConvert(FromUtf32|ToUtf32)?\b", @"\bParse\b", @"\bToString\(",
        ];
        foreach (var file in GradingSupport.SourceFiles())
        {
            var code = GradingSupport.Code(file);
            foreach (var shortcut in shortcuts)
            {
                Assert.True(GradingSupport.Count(code, shortcut) == 0, $"do the bit work yourself: {file} uses {shortcut}");
            }
        }
    }
}
