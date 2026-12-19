package dojo.tsdb;

/** An append-only block of points, compressed as in Facebook's Gorilla. See README.md. */
public final class Chunk {
    private BitWriter bits = new BitWriter();
    private int size;
    private long firstTime;
    private long lastTime;
    private long lastDelta;
    private long lastValueBits;
    private int lastLeading = -1; // -1: no block of meaningful bits yet
    private int lastTrailing;

    /** Adds a point; its time must be after the last one. */
    public void append(long time, double value) {
        if (size > 0 && time <= lastTime) {
            throw new IllegalArgumentException("time " + time + " is not after " + lastTime);
        }
        encode(bits, time, Double.doubleToRawLongBits(value));
    }

    private void encode(BitWriter out, long time, long valueBits) {
        if (size == 0) {
            out.write(time, 64);
            out.write(valueBits, 64);
            firstTime = time;
        } else {
            long delta = time - lastTime;
            writeDeltaOfDelta(out, delta - lastDelta);
            lastDelta = delta;
            writeXor(out, valueBits ^ lastValueBits);
        }
        lastTime = time;
        lastValueBits = valueBits;
        size++;
    }

    private static void writeDeltaOfDelta(BitWriter out, long dod) {
        if (dod == 0) {
            out.write(0b0, 1);
        } else if (fits(dod, 7)) {
            out.write(0b10, 2);
            out.write(dod, 7);
        } else if (fits(dod, 9)) {
            out.write(0b110, 3);
            out.write(dod, 9);
        } else if (fits(dod, 12)) {
            out.write(0b1110, 4);
            out.write(dod, 12);
        } else {
            out.write(0b1111, 4);
            out.write(dod, 64);
        }
    }

    private static boolean fits(long value, int bits) {
        long half = 1L << (bits - 1);
        return value >= -half && value < half;
    }

    private void writeXor(BitWriter out, long xor) {
        if (xor == 0) {
            out.write(0b0, 1);
            return;
        }
        out.write(0b1, 1);
        int leading = Math.min(Long.numberOfLeadingZeros(xor), 31);
        int trailing = Long.numberOfTrailingZeros(xor);
        if (lastLeading >= 0 && leading >= lastLeading && trailing >= lastTrailing) {
            out.write(0b0, 1);
            out.write(xor >>> lastTrailing, 64 - lastLeading - lastTrailing);
        } else {
            int meaningful = 64 - leading - trailing;
            out.write(0b1, 1);
            out.write(leading, 5);
            out.write(meaningful - 1, 6);
            out.write(xor >>> trailing, meaningful);
            lastLeading = leading;
            lastTrailing = trailing;
        }
    }

    /** Every point, in time order. */
    public void forEach(PointConsumer consumer) {
        BitReader in = bits.reader();
        long time = 0;
        long delta = 0;
        long valueBits = 0;
        int leading = 0;
        int trailing = 0;
        for (int i = 0; i < size; i++) {
            if (i == 0) {
                time = in.read(64);
                valueBits = in.read(64);
            } else {
                delta += readDeltaOfDelta(in);
                time += delta;
                if (in.readBit()) {
                    if (in.readBit()) {
                        leading = (int) in.read(5);
                        trailing = 64 - leading - ((int) in.read(6) + 1);
                    }
                    valueBits ^= in.read(64 - leading - trailing) << trailing;
                }
            }
            consumer.accept(time, Double.longBitsToDouble(valueBits));
        }
    }

    private static long readDeltaOfDelta(BitReader in) {
        if (!in.readBit()) {
            return 0;
        }
        if (!in.readBit()) {
            return in.readSigned(7);
        }
        if (!in.readBit()) {
            return in.readSigned(9);
        }
        if (!in.readBit()) {
            return in.readSigned(12);
        }
        return in.read(64);
    }

    public int size() {
        return size;
    }

    /** The compressed size: the bits written, rounded up to whole bytes. */
    public int bytesUsed() {
        return (bits.length() + 7) / 8;
    }

    public long firstTime() {
        requirePoints();
        return firstTime;
    }

    public long lastTime() {
        requirePoints();
        return lastTime;
    }

    private void requirePoints() {
        if (size == 0) {
            throw new IllegalStateException("the chunk is empty");
        }
    }

    int bitLength() {
        return bits.length();
    }

    byte[] toBytes() {
        return bits.toBytes();
    }

    /**
     * A chunk read back from a snapshot. Decoding it again restores the encoder's state, so the
     * chunk can take more points; bits that do not decode into {@code points} points in time order
     * are corrupt.
     */
    static Chunk fromBytes(int points, int bitLength, byte[] bytes) throws CorruptSnapshotException {
        if (points < 1 || points > Series.CHUNK_POINTS || bitLength < 128 || bytes.length != (bitLength + 7) / 8) {
            throw new CorruptSnapshotException("bad chunk header");
        }
        Chunk stored = new Chunk();
        stored.bits = BitWriter.fromBytes(bytes, bitLength);
        stored.size = points;
        Chunk rebuilt = new Chunk();
        try {
            stored.forEach(rebuilt::append);
        } catch (IllegalStateException | IllegalArgumentException e) {
            throw new CorruptSnapshotException("bad chunk: " + e.getMessage());
        }
        if (rebuilt.bitLength() != bitLength) {
            throw new CorruptSnapshotException("bad chunk: extra bits");
        }
        return rebuilt;
    }
}
