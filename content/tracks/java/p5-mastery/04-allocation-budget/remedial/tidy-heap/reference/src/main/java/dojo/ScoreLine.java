package dojo;

/** Adds up a line of scores. */
public final class ScoreLine {
    private ScoreLine() {}

    /** The sum of the scores in "12,7,30", or -1 when the line is not valid. */
    public static long sum(CharSequence line) {
        long sum = 0;
        long score = 0;
        boolean hasDigit = false;
        int length = line.length();
        for (int i = 0; i < length; i++) {
            char c = line.charAt(i);
            if (c >= '0' && c <= '9') {
                int digit = c - '0';
                if (score > (Long.MAX_VALUE - digit) / 10) {
                    return -1;
                }
                score = score * 10 + digit;
                hasDigit = true;
            } else if (c == ',' && hasDigit) {
                if (score > Long.MAX_VALUE - sum) {
                    return -1;
                }
                sum += score;
                score = 0;
                hasDigit = false;
            } else {
                return -1;
            }
        }
        if (!hasDigit || score > Long.MAX_VALUE - sum) {
            return -1;
        }
        return sum + score;
    }
}
