namespace Dojo;

/// <summary>Bits to numbers and text: two's complement, IEEE 754 binary32 and UTF-8, by hand.</summary>
public static class Bits
{
    /// <summary>The width-bit two's complement pattern of value, as 0 and 1 characters.</summary>
    public static string EncodeTwos(long value, int width)
    {
        throw new NotImplementedException("todo write EncodeTwos()");
    }

    /// <summary>The signed value of a two's complement pattern; underscores are ignored.</summary>
    public static long DecodeTwos(string bits)
    {
        throw new NotImplementedException("todo write DecodeTwos()");
    }

    /// <summary>What a signed width-bit integer holds after value overflows it.</summary>
    public static long Wrap(long value, int width)
    {
        throw new NotImplementedException("todo write Wrap()");
    }

    /// <summary>Splits a 32-bit word into the fields of an IEEE 754 binary32 value.</summary>
    public static Float32 DecodeF32(uint word)
    {
        throw new NotImplementedException("todo write DecodeF32()");
    }

    /// <summary>The UTF-8 bytes of one Unicode scalar value.</summary>
    public static byte[] Utf8Encode(int codePoint)
    {
        throw new NotImplementedException("todo write Utf8Encode()");
    }

    /// <summary>The code points of UTF-8 data.</summary>
    public static IReadOnlyList<int> Utf8Decode(byte[] data)
    {
        throw new NotImplementedException("todo write Utf8Decode()");
    }
}
