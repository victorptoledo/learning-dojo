package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.OptionalInt;

/** Bits to numbers and text: two's complement, IEEE 754 binary32 and UTF-8, by hand. */
public final class Bits {
    /** The smallest code point that needs 1, 2, 3 and 4 bytes. */
    private static final int[] SMALLEST = {0, 0x80, 0x800, 0x10000};

    private Bits() {}

    /** The width-bit two's complement pattern of value, as 0 and 1 characters. */
    public static String encodeTwos(long value, int width) {
        if (wrap(value, width) != value) {
            throw new IllegalArgumentException(value + " does not fit in " + width + " bits");
        }
        StringBuilder bits = new StringBuilder();
        for (int i = width - 1; i >= 0; i--) {
            bits.append((value >> i & 1) == 1 ? '1' : '0');
        }
        return bits.toString();
    }

    /** The signed value of a two's complement pattern; underscores are ignored. */
    public static long decodeTwos(String bits) {
        String digits = bits.replace("_", "");
        if (!digits.matches("[01]{1,64}")) {
            throw new IllegalArgumentException("not a bit pattern: \"" + bits + "\"");
        }
        long value = digits.charAt(0) == '1' ? -1 : 0;   // the sign bit fills everything above it
        for (char digit : digits.toCharArray()) {
            value = value << 1 | digit - '0';
        }
        return value;
    }

    /** What a signed width-bit integer holds after value overflows it. */
    public static long wrap(long value, int width) {
        if (width < 1 || width > 64) {
            throw new IllegalArgumentException("the width must be from 1 to 64: " + width);
        }
        int unused = 64 - width;
        return value << unused >> unused;
    }

    /** Splits a 32-bit word into the fields of an IEEE 754 binary32 value. */
    public static Float32 decodeF32(int word) {
        int sign = word >>> 31;
        int biased = word >> 23 & 0xFF;
        int fraction = word & 0x7F_FFFF;
        double factor = sign == 1 ? -1 : 1;
        if (biased == 0xFF) {
            return fraction == 0
                    ? new Float32(sign, biased, fraction, Float32.Kind.INFINITY, OptionalInt.empty(), factor / 0)
                    : new Float32(sign, biased, fraction, Float32.Kind.NAN, OptionalInt.empty(), Double.NaN);
        }
        if (biased == 0 && fraction == 0) {
            return new Float32(sign, biased, fraction, Float32.Kind.ZERO, OptionalInt.empty(), factor * 0);
        }
        boolean normal = biased > 0;
        int exponent = normal ? biased - 127 : -126;
        int significand = normal ? 1 << 23 | fraction : fraction;
        double value = factor * Math.scalb((double) significand, exponent - 23);
        Float32.Kind kind = normal ? Float32.Kind.NORMAL : Float32.Kind.SUBNORMAL;
        return new Float32(sign, biased, fraction, kind, OptionalInt.of(exponent), value);
    }

    /** The UTF-8 bytes of one Unicode scalar value. */
    public static byte[] utf8Encode(int codePoint) {
        if (!isScalar(codePoint)) {
            throw new IllegalArgumentException("U+%X is not a Unicode scalar value".formatted(codePoint));
        }
        if (codePoint < 0x80) {
            return new byte[] {(byte) codePoint};
        }
        if (codePoint < 0x800) {
            return new byte[] {(byte) (0xC0 | codePoint >> 6), continuation(codePoint)};
        }
        if (codePoint < 0x10000) {
            return new byte[] {
                (byte) (0xE0 | codePoint >> 12), continuation(codePoint >> 6), continuation(codePoint)
            };
        }
        return new byte[] {
            (byte) (0xF0 | codePoint >> 18),
            continuation(codePoint >> 12),
            continuation(codePoint >> 6),
            continuation(codePoint)
        };
    }

    /** The code points of UTF-8 data. */
    public static List<Integer> utf8Decode(byte[] data) {
        List<Integer> points = new ArrayList<>();
        int i = 0;
        while (i < data.length) {
            int length = sequenceLength(data[i] & 0xFF, i);
            points.add(readSequence(data, i, length));
            i += length;
        }
        return points;
    }

    private static boolean isScalar(int codePoint) {
        return codePoint >= 0 && codePoint <= 0x10FFFF && (codePoint < 0xD800 || codePoint > 0xDFFF);
    }

    /** The low six bits as a 10xxxxxx byte. */
    private static byte continuation(int bits) {
        return (byte) (0x80 | bits & 0x3F);
    }

    private static int sequenceLength(int lead, int offset) {
        if (lead < 0x80) return 1;
        if ((lead & 0xE0) == 0xC0) return 2;
        if ((lead & 0xF0) == 0xE0) return 3;
        if ((lead & 0xF8) == 0xF0) return 4;
        throw new MalformedUtf8Exception("invalid lead byte", offset);
    }

    private static int readSequence(byte[] data, int start, int length) {
        if (length == 1) {
            return data[start];
        }
        if (start + length > data.length) {
            throw new MalformedUtf8Exception("truncated sequence", start);
        }
        int codePoint = data[start] & 0x7F >> length;
        for (int i = start + 1; i < start + length; i++) {
            if ((data[i] & 0xC0) != 0x80) {
                throw new MalformedUtf8Exception("invalid continuation byte", i);
            }
            codePoint = codePoint << 6 | data[i] & 0x3F;
        }
        if (codePoint < SMALLEST[length - 1]) {
            throw new MalformedUtf8Exception("overlong encoding", start);
        }
        if (!isScalar(codePoint)) {
            throw new MalformedUtf8Exception("not a Unicode scalar value", start);
        }
        return codePoint;
    }
}
