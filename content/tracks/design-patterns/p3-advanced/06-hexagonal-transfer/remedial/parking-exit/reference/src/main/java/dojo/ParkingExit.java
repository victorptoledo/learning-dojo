package dojo;

import java.time.Duration;
import java.time.Instant;

/** The use case: what does this car pay? */
public class ParkingExit {
    private static final Duration FREE = Duration.ofMinutes(15);
    private static final Duration HOUR = Duration.ofHours(1);

    private final Prices prices;

    public ParkingExit(Prices prices) {
        this.prices = prices;
    }

    public long fee(String zone, Instant in, Instant out) {
        if (out.isBefore(in)) {
            throw new IllegalArgumentException("out is before in");
        }
        Rate rate = prices.rateOf(zone);
        Duration stay = Duration.between(in, out);
        if (stay.compareTo(FREE) <= 0) {
            return 0;
        }
        Duration lastDay = stay.minusDays(stay.toDays());
        long startedHours = lastDay.plus(HOUR).minusNanos(1).dividedBy(HOUR);
        return stay.toDays() * rate.centsPerDay() + Math.min(startedHours * rate.centsPerHour(), rate.centsPerDay());
    }
}
