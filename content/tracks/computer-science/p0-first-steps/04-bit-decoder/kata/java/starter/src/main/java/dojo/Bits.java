package dojo;

import java.util.List;

/** Bits to numbers and text: two's complement, IEEE 754 binary32 and UTF-8, by hand. */
public final class Bits {
    private Bits() {}

    /** The width-bit two's complement pattern of value, as 0 and 1 characters. */
    public static String encodeTwos(long value, int width) {
        throw new UnsupportedOperationException("todo: write encodeTwos()");
    }

    /** The signed value of a two's complement pattern; underscores are ignored. */
    public static long decodeTwos(String bits) {
        throw new UnsupportedOperationException("todo: write decodeTwos()");
    }

    /** What a signed width-bit integer holds after value overflows it. */
    public static long wrap(long value, int width) {
        throw new UnsupportedOperationException("todo: write wrap()");
    }

    /** Splits a 32-bit word into the fields of an IEEE 754 binary32 value. */
    public static Float32 decodeF32(int word) {
        throw new UnsupportedOperationException("todo: write decodeF32()");
    }

    /** The UTF-8 bytes of one Unicode scalar value. */
    public static byte[] utf8Encode(int codePoint) {
        throw new UnsupportedOperationException("todo: write utf8Encode()");
    }

    /** The code points of UTF-8 data. */
    public static List<Integer> utf8Decode(byte[] data) {
        throw new UnsupportedOperationException("todo: write utf8Decode()");
    }
}
