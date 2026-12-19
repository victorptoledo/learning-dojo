package dojo.tsdb;

import java.util.Arrays;

/** A growing stream of bits, written most significant bit first. */
final class BitWriter {
    private long[] words = new long[4];
    private int length;

    /** Appends the low {@code count} bits of {@code value}, highest first. */
    void write(long value, int count) {
        for (int i = count - 1; i >= 0; i--) {
            if (length == words.length * 64) {
                words = Arrays.copyOf(words, words.length * 2);
            }
            if (((value >>> i) & 1L) != 0) {
                words[length >>> 6] |= 1L << (63 - (length & 63));
            }
            length++;
        }
    }

    int length() {
        return length;
    }

    BitReader reader() {
        return new BitReader(words, length);
    }

    /** The bits as bytes: the first bit is the highest bit of the first byte. */
    byte[] toBytes() {
        byte[] bytes = new byte[(length + 7) / 8];
        for (int i = 0; i < bytes.length; i++) {
            bytes[i] = (byte) (words[i >>> 3] >>> (56 - 8 * (i & 7)));
        }
        return bytes;
    }

    static BitWriter fromBytes(byte[] bytes, int length) {
        BitWriter writer = new BitWriter();
        writer.words = new long[Math.max(4, (length + 63) / 64)];
        for (int i = 0; i < bytes.length; i++) {
            writer.words[i >>> 3] |= (bytes[i] & 0xFFL) << (56 - 8 * (i & 7));
        }
        writer.length = length;
        return writer;
    }
}
