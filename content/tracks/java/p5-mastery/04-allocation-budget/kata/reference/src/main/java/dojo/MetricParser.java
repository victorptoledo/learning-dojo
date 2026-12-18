package dojo;

/**
 * Parses StatsD-style lines, {@code name:value|type}, on a hot path: no allocation per line.
 */
public final class MetricParser {
    private long rejected;

    /** Parses one line and hands it to the sink; returns false (and counts it) when it is malformed. */
    public boolean parse(CharSequence line, MetricSink sink) {
        int length = line.length();
        int colon = -1;
        for (int i = 0; i < length; i++) {
            if (line.charAt(i) == ':') {
                colon = i;
                break;
            }
        }
        if (colon <= 0) {
            return reject();
        }
        for (int i = 0; i < colon; i++) {
            char c = line.charAt(i);
            boolean ok = (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '.' || c == '_';
            if (!ok) {
                return reject();
            }
        }
        int i = colon + 1;
        boolean negative = false;
        if (i < length && line.charAt(i) == '-') {
            negative = true;
            i++;
        }
        int digitsStart = i;
        long value = 0;
        while (i < length && line.charAt(i) >= '0' && line.charAt(i) <= '9') {
            int digit = line.charAt(i) - '0';
            if (value > (Long.MAX_VALUE - digit) / 10) {
                return reject();
            }
            value = value * 10 + digit;
            i++;
        }
        if (i == digitsStart || i + 2 != length || line.charAt(i) != '|') {
            return reject();
        }
        char type = line.charAt(i + 1);
        if (type != 'c' && type != 'g' && type != 't') {
            return reject();
        }
        sink.accept(line, 0, colon, negative ? -value : value, type);
        return true;
    }

    /** How many lines this parser rejected so far. */
    public long rejected() {
        return rejected;
    }

    private boolean reject() {
        rejected++;
        return false;
    }
}
