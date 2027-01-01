namespace Dojo;

/// <summary>Bits to numbers and text: two's complement, IEEE 754 binary32 and UTF-8, by hand.</summary>
public static class Bits
{
    /// <summary>The width-bit two's complement pattern of value, as 0 and 1 characters.</summary>
    public static string EncodeTwos(long value, int width)
    {
        if (Wrap(value, width) != value)
        {
            throw new ArgumentOutOfRangeException(nameof(value), $"{value} does not fit in {width} bits");
        }
        var bits = new char[width];
        for (var i = 0; i < width; i++)
        {
            bits[width - 1 - i] = (value >> i & 1) == 1 ? '1' : '0';
        }
        return new string(bits);
    }

    /// <summary>The signed value of a two's complement pattern; underscores are ignored.</summary>
    public static long DecodeTwos(string bits)
    {
        var digits = bits.Replace("_", "");
        if (digits.Length is < 1 or > 64 || digits.Any(digit => digit is not ('0' or '1')))
        {
            throw new FormatException($"not a bit pattern: \"{bits}\"");
        }
        var value = digits[0] == '1' ? -1L : 0L;   // the sign bit fills everything above it
        foreach (var digit in digits)
        {
            value = value << 1 | (digit == '1' ? 1L : 0L);
        }
        return value;
    }

    /// <summary>What a signed width-bit integer holds after value overflows it.</summary>
    public static long Wrap(long value, int width)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(width, 1);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(width, 64);
        var unused = 64 - width;
        return value << unused >> unused;
    }

    /// <summary>Splits a 32-bit word into the fields of an IEEE 754 binary32 value.</summary>
    public static Float32 DecodeF32(uint word)
    {
        var sign = (int)(word >> 31);
        var biased = (int)(word >> 23 & 0xFF);
        var fraction = (int)(word & 0x7F_FFFF);
        var factor = sign == 1 ? -1.0 : 1.0;
        var (kind, exponent, value) = (biased, fraction) switch
        {
            (0xFF, 0) => (FloatKind.Infinity, (int?)null, factor * double.PositiveInfinity),
            (0xFF, _) => (FloatKind.NaN, null, double.NaN),
            (0, 0) => (FloatKind.Zero, null, factor * 0),
            (0, _) => (FloatKind.Subnormal, -126, factor * Math.ScaleB(fraction, -126 - 23)),
            _ => (FloatKind.Normal, biased - 127, factor * Math.ScaleB(1 << 23 | fraction, biased - 127 - 23)),
        };
        return new Float32(sign, biased, fraction, kind, exponent, value);
    }

    /// <summary>The UTF-8 bytes of one Unicode scalar value.</summary>
    public static byte[] Utf8Encode(int codePoint)
    {
        if (!IsScalar(codePoint))
        {
            throw new ArgumentOutOfRangeException(nameof(codePoint), $"U+{codePoint:X} is not a Unicode scalar value");
        }
        return codePoint switch
        {
            < 0x80 => [(byte)codePoint],
            < 0x800 => [(byte)(0xC0 | codePoint >> 6), Continuation(codePoint)],
            < 0x10000 => [(byte)(0xE0 | codePoint >> 12), Continuation(codePoint >> 6), Continuation(codePoint)],
            _ =>
            [
                (byte)(0xF0 | codePoint >> 18),
                Continuation(codePoint >> 12),
                Continuation(codePoint >> 6),
                Continuation(codePoint),
            ],
        };
    }

    /// <summary>The code points of UTF-8 data.</summary>
    public static IReadOnlyList<int> Utf8Decode(byte[] data)
    {
        var points = new List<int>();
        for (var i = 0; i < data.Length;)
        {
            var (length, smallest) = data[i] switch
            {
                < 0x80 => (1, 0),
                >= 0xC0 and < 0xE0 => (2, 0x80),
                >= 0xE0 and < 0xF0 => (3, 0x800),
                >= 0xF0 and < 0xF8 => (4, 0x10000),
                _ => throw new MalformedUtf8Exception("invalid lead byte", i),
            };
            points.Add(length == 1 ? data[i] : ReadSequence(data, i, length, smallest));
            i += length;
        }
        return points;
    }

    private static bool IsScalar(int codePoint) => codePoint is (>= 0 and < 0xD800) or (> 0xDFFF and <= 0x10FFFF);

    /// <summary>The low six bits as a 10xxxxxx byte.</summary>
    private static byte Continuation(int bits) => (byte)(0x80 | bits & 0x3F);

    private static int ReadSequence(byte[] data, int start, int length, int smallest)
    {
        if (start + length > data.Length)
        {
            throw new MalformedUtf8Exception("truncated sequence", start);
        }
        var codePoint = data[start] & 0x7F >> length;
        for (var i = start + 1; i < start + length; i++)
        {
            if ((data[i] & 0xC0) != 0x80)
            {
                throw new MalformedUtf8Exception("invalid continuation byte", i);
            }
            codePoint = codePoint << 6 | data[i] & 0x3F;
        }
        if (codePoint < smallest)
        {
            throw new MalformedUtf8Exception("overlong encoding", start);
        }
        return IsScalar(codePoint) ? codePoint : throw new MalformedUtf8Exception("not a Unicode scalar value", start);
    }
}
