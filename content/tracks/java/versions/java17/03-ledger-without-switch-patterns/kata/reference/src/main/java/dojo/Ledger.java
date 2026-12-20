package dojo;

import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Reads a list of account events, oldest first, on Java 17. */
public final class Ledger {
    private Ledger() {}

    /** "deposit 500 to alice", "withdrawal 200 from bob", "transfer 300 from alice to bob". */
    public static String describe(Event event) {
        if (event instanceof Event.Deposit d) {
            return "deposit " + d.cents() + " to " + d.account();
        } else if (event instanceof Event.Withdrawal w) {
            return "withdrawal " + w.cents() + " from " + w.account();
        } else if (event instanceof Event.Transfer t) {
            return "transfer " + t.cents() + " from " + t.from() + " to " + t.to();
        }
        throw new IllegalArgumentException("unknown event " + event);
    }

    /** The balance of every account, in the order each account first appears. */
    public static Map<String, Long> balances(List<Event> events) {
        Map<String, Long> balances = new LinkedHashMap<>();
        for (Event event : events) {
            if (event instanceof Event.Deposit d) {
                balances.merge(d.account(), d.cents(), Long::sum);
            } else if (event instanceof Event.Withdrawal w) {
                balances.merge(w.account(), -w.cents(), Long::sum);
            } else if (event instanceof Event.Transfer t) {
                balances.merge(t.from(), -t.cents(), Long::sum);
                balances.merge(t.to(), t.cents(), Long::sum);
            } else {
                throw new IllegalArgumentException("unknown event " + event);
            }
        }
        return Collections.unmodifiableMap(balances);
    }

    /** The last n events, newest first. */
    public static List<Event> newest(List<Event> events, int n) {
        if (n < 0) {
            throw new IllegalArgumentException("n must not be negative, was " + n);
        }
        List<Event> newest = new ArrayList<>();
        for (int i = events.size() - 1; i >= 0 && newest.size() < n; i--) {
            newest.add(events.get(i));
        }
        return List.copyOf(newest);
    }
}
