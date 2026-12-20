package dojo.tsdb;

/** Receives points without boxing them. */
@FunctionalInterface
public interface PointConsumer {
    void accept(long time, double value);
}
