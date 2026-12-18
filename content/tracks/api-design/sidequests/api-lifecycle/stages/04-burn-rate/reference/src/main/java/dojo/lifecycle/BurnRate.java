package dojo.lifecycle;

import java.util.ArrayList;
import java.util.List;
import java.util.TreeMap;

/** Multi-window, multi-burn-rate alerts on an availability SLO, from per-minute request counts. */
public final class BurnRate {

    public static final int BUDGET_WINDOW = 30 * 24 * 60;

    /** severity, long window, short window (minutes) and the burn rate both must reach. */
    public record Rule(String severity, int longWindow, int shortWindow, double threshold) {}

    public static final List<Rule> RULES = List.of(
            new Rule("page", 60, 5, 14.4),
            new Rule("page", 360, 30, 6),
            new Rule("ticket", 4320, 360, 1));

    private record Counts(long total, long errors) {}

    private final double slo;
    private final TreeMap<Long, Counts> minutes = new TreeMap<>();

    public BurnRate(double slo) {
        if (!(slo > 0 && slo < 1)) {
            throw new IllegalArgumentException("the SLO is a fraction between 0 and 1");
        }
        this.slo = slo;
    }

    public void record(long minute, long total, long errors) {
        if (errors > total || errors < 0) {
            throw new IllegalArgumentException("errors must be between 0 and total");
        }
        minutes.merge(minute, new Counts(total, errors), (a, b) -> new Counts(a.total() + b.total(), a.errors() + b.errors()));
    }

    private Counts window(long now, int length) {
        long total = 0;
        long errors = 0;
        for (Counts c : minutes.subMap(now - length, false, now, true).values()) {
            total += c.total();
            errors += c.errors();
        }
        return new Counts(total, errors);
    }

    /** The error ratio over the window divided by the ratio the SLO allows: 1 spends the budget exactly in time. */
    public double burnRate(long now, int windowMinutes) {
        Counts c = window(now, windowMinutes);
        if (c.total() == 0) {
            return 0;
        }
        return Math.round((double) c.errors() / c.total() / (1 - slo) * 100) / 100.0;
    }

    public List<String> alerts(long now) {
        List<String> fired = new ArrayList<>();
        for (Rule rule : RULES) {
            if (burnRate(now, rule.longWindow()) >= rule.threshold() && burnRate(now, rule.shortWindow()) >= rule.threshold()) {
                fired.add(rule.severity() + ": " + rule.longWindow() + "m/" + rule.shortWindow() + "m at " + rule.threshold() + "x");
            }
        }
        return fired;
    }

    /** The share of the 30-day error budget still left (negative once overspent), 3 decimals. */
    public double budgetRemaining(long now) {
        Counts c = window(now, BUDGET_WINDOW);
        if (c.total() == 0) {
            return 1;
        }
        double allowed = c.total() * (1 - slo);
        return Math.round((1 - c.errors() / allowed) * 1000) / 1000.0;
    }
}
