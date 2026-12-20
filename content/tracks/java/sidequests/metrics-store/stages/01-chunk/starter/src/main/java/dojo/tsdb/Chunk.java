package dojo.tsdb;

/** An append-only block of points, compressed as in Facebook's Gorilla. See README.md. */
public final class Chunk {

    public void append(long time, double value) {
        throw new UnsupportedOperationException("todo: append");
    }

    public void forEach(PointConsumer consumer) {
        throw new UnsupportedOperationException("todo: forEach");
    }

    public int size() {
        throw new UnsupportedOperationException("todo: size");
    }

    public int bytesUsed() {
        throw new UnsupportedOperationException("todo: bytesUsed");
    }

    public long firstTime() {
        throw new UnsupportedOperationException("todo: firstTime");
    }

    public long lastTime() {
        throw new UnsupportedOperationException("todo: lastTime");
    }
}
