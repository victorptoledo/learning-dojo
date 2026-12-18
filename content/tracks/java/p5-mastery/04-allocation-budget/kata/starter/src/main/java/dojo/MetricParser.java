package dojo;

/**
 * Parses StatsD-style lines, {@code name:value|type}, on a hot path: no allocation per line.
 *
 * <p>Correct, but every line allocates a String array, three Strings, maybe an exception and a
 * boxed Long. At 200,000 lines a second that is the garbage the GC log complained about.
 */
public final class MetricParser {
    private long rejected;

    /** Parses one line and hands it to the sink; returns false (and counts it) when it is malformed. */
    public boolean parse(CharSequence line, MetricSink sink) {
        String text = line.toString();
        String[] parts = text.split("[:|]");
        if (parts.length != 3 || parts[0].isEmpty() || !parts[0].matches("[a-z0-9._]+")
                || parts[2].length() != 1 || "cgt".indexOf(parts[2].charAt(0)) < 0
                || text.indexOf(':') != parts[0].length()) {
            rejected++;
            return false;
        }
        Long value;
        try {
            value = Long.valueOf(parts[1]);
        } catch (NumberFormatException e) {
            rejected++;
            return false;
        }
        if (parts[1].startsWith("+")) {
            rejected++;
            return false;
        }
        sink.accept(line, 0, parts[0].length(), value, parts[2].charAt(0));
        return true;
    }

    /** How many lines this parser rejected so far. */
    public long rejected() {
        return rejected;
    }
}
