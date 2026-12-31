package dojo;

import java.util.Map;

/** Adds up a month. */
public final class Wallet {
    private Wallet() {}

    public static long balance(Month month) {
        throw new UnsupportedOperationException("todo balance of " + month);
    }

    public static String describe(Entry entry) {
        throw new UnsupportedOperationException("todo describe " + entry);
    }

    /** Category to cents spent, sorted by category. */
    public static Map<String, Long> spentByCategory(Month month) {
        throw new UnsupportedOperationException("todo spentByCategory of " + month);
    }

    /** The biggest expense, or null when nothing was spent. */
    public static Entry.Spent biggest(Month month) {
        throw new UnsupportedOperationException("todo biggest of " + month);
    }
}
