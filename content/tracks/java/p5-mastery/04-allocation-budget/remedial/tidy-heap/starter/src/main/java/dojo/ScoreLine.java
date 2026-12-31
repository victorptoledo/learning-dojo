package dojo;

/** Adds up a line of scores. */
public final class ScoreLine {
    private ScoreLine() {}

    /** The sum of the scores in "12,7,30", or -1 when the line is not valid. */
    public static long sum(CharSequence line) {
        // todo: correct, but it allocates on every call
        try {
            long sum = 0;
            for (String part : line.toString().split(",", -1)) {
                if (!part.chars().allMatch(c -> c >= '0' && c <= '9')) {
                    return -1;
                }
                sum = Math.addExact(sum, Long.parseLong(part));
            }
            return sum;
        } catch (NumberFormatException | ArithmeticException e) {
            return -1;
        }
    }
}
