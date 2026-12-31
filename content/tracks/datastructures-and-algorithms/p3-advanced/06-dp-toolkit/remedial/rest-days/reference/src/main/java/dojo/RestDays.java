package dojo;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** The best work plan without two days in a row. */
public class RestDays {
    public static long most(int[] pay) {
        long[] best = table(pay);
        return best[pay.length];
    }

    /** best[i] is the most money of the first i days. */
    private static long[] table(int[] pay) {
        long[] best = new long[pay.length + 1];
        for (int i = 1; i <= pay.length; i++) {
            long before = i >= 2 ? best[i - 2] : 0;
            best[i] = Math.max(best[i - 1], before + pay[i - 1]);
        }
        return best;
    }

    /** The days to work, in order. */
    public static List<Integer> days(int[] pay) {
        long[] best = table(pay);
        List<Integer> days = new ArrayList<>();
        int i = pay.length;
        while (i > 0) {
            if (best[i] == best[i - 1]) {
                i--;
            } else {
                days.add(i - 1);
                i -= 2;
            }
        }
        Collections.reverse(days);
        return days;
    }
}
