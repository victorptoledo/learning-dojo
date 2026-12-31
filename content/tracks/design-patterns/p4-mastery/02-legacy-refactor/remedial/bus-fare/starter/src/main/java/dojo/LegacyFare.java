package dojo;

/** The old code. It is ugly and it is right. Do not change it. */
public class LegacyFare {
    public static int calc(int t, boolean n, int z, boolean c) {
        int p = 200;
        if (z > 1) {
            if (z > 5) {
                p = p + 4 * 80;
                p = p + (z - 5) * 40;
            } else {
                p = p + (z - 1) * 80;
            }
        }
        if (n) {
            p = p + 150;
        }
        if (t == 1) {
            // full price
        } else {
            if (t == 2) {
                p = p / 2;
            } else if (t == 3) {
                p = p - p * 25 / 100;
            } else {
                if (t == 4) {
                    p = p - p * 40 / 100;
                    if (p > 400) {
                        p = 400;
                    }
                }
            }
        }
        if (c) {
            p = p - 20;
            p = p / 5 * 5;
        }
        return p;
    }
}
