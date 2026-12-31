package dojo;

import java.time.Duration;
import java.util.List;
import java.util.function.Function;

/** A promise, and how much of it is used up. */
public class Slo {
    private static final double TINY = 1e-9;

    public record Count(long total, long bad) {}

    public enum Alarm {
        NONE,
        TICKET,
        PAGE
    }

    private record Rule(Alarm alarm, double rate, Duration longWindow, Duration shortWindow) {}

    /** The most urgent rules come first. */
    private static final List<Rule> RULES = List.of(
            new Rule(Alarm.PAGE, 14.4, Duration.ofHours(1), Duration.ofMinutes(5)),
            new Rule(Alarm.PAGE, 6, Duration.ofHours(6), Duration.ofMinutes(30)),
            new Rule(Alarm.TICKET, 1, Duration.ofDays(3), Duration.ofHours(6)));

    private final double allowedPart;
    private final int days;

    public Slo(double target, int days) {
        this.allowedPart = 1 - target;
        this.days = days;
    }

    public long allowed(long total) {
        return (long) Math.floor(total * allowedPart + TINY);
    }

    public double left(Count month) {
        return 1 - burnRate(month);
    }

    public double burnRate(Count count) {
        return count.total() == 0 ? 0 : (double) count.bad() / count.total() / allowedPart;
    }

    public double daysUntilEmpty(double burnRate) {
        return burnRate == 0 ? Double.POSITIVE_INFINITY : days / burnRate;
    }

    public Alarm alarm(Function<Duration, Count> last) {
        return RULES.stream()
                .filter(rule -> burns(last.apply(rule.longWindow()), rule.rate()) && burns(last.apply(rule.shortWindow()), rule.rate()))
                .map(Rule::alarm)
                .findFirst()
                .orElse(Alarm.NONE);
    }

    private boolean burns(Count count, double rate) {
        return burnRate(count) >= rate - TINY;
    }
}
