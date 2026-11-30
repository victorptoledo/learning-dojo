package dojo.overload;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;

/** How long a request may still take, carried from service to service. See README.md. */
public final class Deadline {

    public static final Duration DEFAULT_BUDGET = Duration.ofSeconds(5);
    public static final Duration MAX_BUDGET = Duration.ofSeconds(30);
    public static final Duration MARGIN = Duration.ofMillis(20);
    public static final Duration MIN_CALL = Duration.ofMillis(10);

    private final Clock clock;
    private final Instant end;

    private Deadline(Clock clock, Instant end) {
        this.clock = clock;
        this.end = end;
    }

    public static Deadline after(Clock clock, Duration budget) {
        if (budget == null || budget.isNegative() || budget.isZero()) {
            throw new IllegalArgumentException("a budget must be positive");
        }
        Duration capped = budget.compareTo(MAX_BUDGET) > 0 ? MAX_BUDGET : budget;
        return new Deadline(clock, clock.instant().plus(capped));
    }

    public static Deadline fromHeader(Clock clock, String value) {
        String text = value == null ? "" : value.strip();
        if (text.isEmpty() || !text.chars().allMatch(c -> c >= '0' && c <= '9')) {
            return after(clock, DEFAULT_BUDGET);
        }
        if (text.length() > 9) {
            return after(clock, MAX_BUDGET);
        }
        long millis = Long.parseLong(text);
        if (millis == 0) {
            return after(clock, DEFAULT_BUDGET);
        }
        return after(clock, Duration.ofMillis(millis));
    }

    public Duration remaining() {
        Duration left = Duration.between(clock.instant(), end);
        return left.isNegative() ? Duration.ZERO : left;
    }

    public boolean expired() {
        return remaining().isZero();
    }

    public Duration forCall(Duration callTimeout) {
        Duration usable = remaining().minus(MARGIN);
        Duration timeout = callTimeout.compareTo(usable) < 0 ? callTimeout : usable;
        if (timeout.compareTo(MIN_CALL) < 0) {
            throw new Rejected("deadline exceeded");
        }
        return timeout;
    }

    public String toHeader() {
        long millis = remaining().toMillis();
        if (millis == 0) {
            throw new Rejected("deadline exceeded");
        }
        return Long.toString(millis);
    }
}
