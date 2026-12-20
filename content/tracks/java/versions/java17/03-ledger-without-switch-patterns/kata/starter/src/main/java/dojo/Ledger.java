package dojo;

import java.util.List;
import java.util.Map;

/** Reads a list of account events, oldest first, on Java 17. */
public final class Ledger {
    private Ledger() {}

    /** "deposit 500 to alice", "withdrawal 200 from bob", "transfer 300 from alice to bob". */
    public static String describe(Event event) {
        throw new UnsupportedOperationException("todo describe " + event);
    }

    /** The balance of every account, in the order each account first appears. */
    public static Map<String, Long> balances(List<Event> events) {
        throw new UnsupportedOperationException("todo balances of " + events.size() + " events");
    }

    /** The last n events, newest first. */
    public static List<Event> newest(List<Event> events, int n) {
        throw new UnsupportedOperationException("todo newest " + n + " of " + events.size() + " events");
    }
}
