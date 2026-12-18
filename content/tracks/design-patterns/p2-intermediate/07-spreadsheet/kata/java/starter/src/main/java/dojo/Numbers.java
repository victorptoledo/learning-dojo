package dojo;

/** Given: how a value is written in a report. Whole numbers have no decimals. */
public final class Numbers {
    private Numbers() {}

    public static String format(double value) {
        if (value == Math.rint(value) && Math.abs(value) < 1e15) {
            return Long.toString((long) value);
        }
        return Double.toString(value);
    }
}
