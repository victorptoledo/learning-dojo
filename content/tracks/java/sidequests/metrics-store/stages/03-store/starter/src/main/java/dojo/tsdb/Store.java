package dojo.tsdb;

import java.util.List;

/** Many series, safe to use from many threads. See README.md. */
public final class Store {

    public boolean append(String name, long time, double value) {
        throw new UnsupportedOperationException("todo: append");
    }

    public long rejected() {
        throw new UnsupportedOperationException("todo: rejected");
    }

    public List<String> names() {
        throw new UnsupportedOperationException("todo: names");
    }

    public int size(String name) {
        throw new UnsupportedOperationException("todo: size");
    }

    public long bytesUsed() {
        throw new UnsupportedOperationException("todo: bytesUsed");
    }

    public void range(String name, long from, long to, PointConsumer consumer) {
        throw new UnsupportedOperationException("todo: range");
    }

    public List<Bucket> downsample(String name, long from, long to, long step, Aggregate aggregate) {
        throw new UnsupportedOperationException("todo: downsample");
    }
}
