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
}
