package dojo.tsdb;

import java.util.List;

/** A named series of points kept in chunks of {@link #CHUNK_POINTS}. See README.md. */
public final class Series {
    public static final int CHUNK_POINTS = 120;

    public Series(String name) {
    }

    public String name() {
        throw new UnsupportedOperationException("todo: name");
    }

    public void append(long time, double value) {
        throw new UnsupportedOperationException("todo: append");
    }

    public int size() {
        throw new UnsupportedOperationException("todo: size");
    }

    public int chunkCount() {
        throw new UnsupportedOperationException("todo: chunkCount");
    }

    public long bytesUsed() {
        throw new UnsupportedOperationException("todo: bytesUsed");
    }

    public long lastTime() {
        throw new UnsupportedOperationException("todo: lastTime");
    }

    public void range(long from, long to, PointConsumer consumer) {
        throw new UnsupportedOperationException("todo: range");
    }

    public List<Bucket> downsample(long from, long to, long step, Aggregate aggregate) {
        throw new UnsupportedOperationException("todo: downsample");
    }
}
