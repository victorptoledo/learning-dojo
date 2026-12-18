package dojo;

/**
 * Receives one parsed metric. The name is the characters {@code line[nameStart, nameEnd)}, so
 * nobody has to copy it into a new String. Given; do not change.
 */
public interface MetricSink {
    void accept(CharSequence line, int nameStart, int nameEnd, long value, char type);
}
