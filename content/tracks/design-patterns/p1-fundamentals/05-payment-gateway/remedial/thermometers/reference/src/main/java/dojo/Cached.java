package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;

/** Gives the same answer again for a while. */
public class Cached implements Thermometer {
    private final Thermometer inner;
    private final Duration age;
    private final Clock clock;
    private double last;
    private Instant until = Instant.MIN;

    public Cached(Thermometer inner, Duration age, Clock clock) {
        this.inner = inner;
        this.age = age;
        this.clock = clock;
    }

    @Override
    public double celsius() {
        Instant now = clock.instant();
        if (!now.isBefore(until)) {
            last = inner.celsius();
            until = now.plus(age);
        }
        return last;
    }
}
