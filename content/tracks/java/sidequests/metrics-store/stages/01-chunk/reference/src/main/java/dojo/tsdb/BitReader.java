package dojo.tsdb;

/** Reads what a {@link BitWriter} wrote. */
final class BitReader {
    private final long[] words;
    private final int length;
    private int position;

    BitReader(long[] words, int length) {
        this.words = words;
        this.length = length;
    }

    /** The next {@code count} bits as the low bits of a long. */
    long read(int count) {
        if (position + count > length) {
            throw new IllegalStateException("read past the end of the bits");
        }
        long value = 0;
        for (int i = 0; i < count; i++) {
            long bit = (words[position >>> 6] >>> (63 - (position & 63))) & 1L;
            value = (value << 1) | bit;
            position++;
        }
        return value;
    }

    /** The next {@code count} bits as a signed number in two's complement. */
    long readSigned(int count) {
        long value = read(count);
        return count == 64 ? value : (value << (64 - count)) >> (64 - count);
    }

    boolean readBit() {
        return read(1) != 0;
    }
}
