package dojo;

import java.time.Duration;
import java.util.function.Function;

/** A promise, and how much of it is used up. */
public class Slo {
    public record Count(long total, long bad) {}

    public enum Alarm {
        NONE,
        TICKET,
        PAGE
    }

    public Slo(double target, int days) {
        // todo
    }

    public long allowed(long total) {
        throw new UnsupportedOperationException("todo allowed");
    }

    public double left(Count month) {
        throw new UnsupportedOperationException("todo left");
    }

    public double burnRate(Count count) {
        throw new UnsupportedOperationException("todo burnRate");
    }

    public double daysUntilEmpty(double burnRate) {
        throw new UnsupportedOperationException("todo daysUntilEmpty");
    }

    public Alarm alarm(Function<Duration, Count> last) {
        throw new UnsupportedOperationException("todo alarm");
    }
}
