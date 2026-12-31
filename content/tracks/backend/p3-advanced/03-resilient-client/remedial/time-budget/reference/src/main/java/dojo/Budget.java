package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;

/** The time that all calls of a request share. */
public class Budget {
    private final Clock clock;
    private final Instant deadline;

    public Budget(Duration total, Clock clock) {
        this.clock = clock;
        this.deadline = clock.instant().plus(total);
    }

    private static Duration min(Duration a, Duration b) {
        return a.compareTo(b) < 0 ? a : b;
    }

    private static Duration notNegative(Duration time) {
        return time.isNegative() ? Duration.ZERO : time;
    }

    public Duration left() {
        return notNegative(Duration.between(clock.instant(), deadline));
    }

    public Duration timeout(Duration wanted) {
        Duration left = left();
        if (left.isZero()) {
            throw new TooLate("no time left");
        }
        return min(wanted, left);
    }

    public Budget share(Duration most, Duration reserve) {
        return new Budget(min(most, notNegative(left().minus(reserve))), clock);
    }
}
