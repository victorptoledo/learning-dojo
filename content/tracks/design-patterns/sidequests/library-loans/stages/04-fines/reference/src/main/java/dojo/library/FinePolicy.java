package dojo.library;

/** A fine as a strategy: cents owed for a number of days late. Policies combine into new ones. See README.md. */
@FunctionalInterface
public interface FinePolicy {

    long cents(long daysLate);

    static FinePolicy none() {
        return days -> 0;
    }

    static FinePolicy perDay(long cents) {
        if (cents < 0) {
            throw new IllegalArgumentException("a fine cannot be negative");
        }
        return days -> days * cents;
    }

    default FinePolicy afterGrace(int days) {
        if (days < 0) {
            throw new IllegalArgumentException("grace cannot be negative");
        }
        return late -> late <= days ? 0 : cents(late - days);
    }

    default FinePolicy cappedAt(long max) {
        return late -> Math.min(max, cents(late));
    }

    default FinePolicy plus(FinePolicy other) {
        return late -> late <= 0 ? 0 : cents(late) + other.cents(late);
    }
}
