package dojo;

import dojo.Entry.Earned;
import dojo.Entry.Moved;
import dojo.Entry.Spent;
import java.util.Map;
import java.util.TreeMap;

/** Adds up a month. */
public final class Wallet {
    private Wallet() {}

    public static long balance(Month month) {
        long balance = 0;
        for (Entry entry : month.entries()) {
            balance += switch (entry) {
                case Earned(_, long cents) -> cents;
                case Spent(_, long cents) -> -cents;
                case Moved(long cents) -> -cents;
            };
        }
        return balance;
    }

    public static String describe(Entry entry) {
        return switch (entry) {
            case Earned(String from, long cents) -> "+" + cents + " from " + from;
            case Spent(String category, long cents) -> "-" + cents + " for " + category;
            case Moved(long cents) -> "-" + cents + " to the piggy bank";
        };
    }

    /** Category to cents spent, sorted by category. */
    public static Map<String, Long> spentByCategory(Month month) {
        Map<String, Long> spent = new TreeMap<>();
        for (Entry entry : month.entries()) {
            if (entry instanceof Spent(String category, long cents)) {
                spent.merge(category, cents, Long::sum);
            }
        }
        return spent;
    }

    /** The biggest expense, or null when nothing was spent. */
    public static Spent biggest(Month month) {
        Spent biggest = null;
        for (Entry entry : month.entries()) {
            if (entry instanceof Spent spent && (biggest == null || spent.cents() > biggest.cents())) {
                biggest = spent;
            }
        }
        return biggest;
    }
}
