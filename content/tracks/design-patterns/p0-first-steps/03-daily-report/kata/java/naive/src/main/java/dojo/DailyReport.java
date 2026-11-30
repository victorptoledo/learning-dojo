package dojo;

import java.time.Clock;
import java.time.LocalDate;
import java.util.Map;
import java.util.TreeMap;

/**
 * Naive: the source and the clock are injected, so it is testable, but render() still adds
 * up and formats by itself. The structure tests must catch it.
 */
public class DailyReport {
    private final SaleSource source;
    private final Clock clock;

    public DailyReport(SaleSource source, Clock clock) {
        this.source = source;
        this.clock = clock;
    }

    public static DailyReport withDefaults() {
        return new DailyReport(new SaleArchive(), Clock.systemDefaultZone());
    }

    public String render() {
        LocalDate today = LocalDate.now(clock);
        Map<String, Long> totals = new TreeMap<>();
        long grand = 0;
        for (Sale sale : source.salesOn(today)) {
            totals.merge(sale.product(), sale.cents(), Long::sum);
            grand += sale.cents();
        }
        if (totals.isEmpty()) {
            return "No sales on " + today;
        }
        StringBuilder out = new StringBuilder("Sales on " + today + "\n");
        for (Map.Entry<String, Long> entry : totals.entrySet()) {
            out.append(entry.getKey()).append(": ").append(String.format("%d.%02d", entry.getValue() / 100, entry.getValue() % 100)).append('\n');
        }
        out.append("TOTAL: ").append(String.format("%d.%02d", grand / 100, grand % 100));
        return out.toString();
    }
}
