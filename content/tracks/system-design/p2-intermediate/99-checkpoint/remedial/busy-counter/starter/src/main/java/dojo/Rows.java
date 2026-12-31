package dojo;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

/** The table with the counts. A row that is not there counts as 0. */
public class Rows {
    private final Map<String, Long> rows = new ConcurrentHashMap<>();
    public final AtomicInteger reads = new AtomicInteger();

    public void add(String row, long amount) {
        rows.merge(row, amount, Long::sum);
    }

    public long read(String row) {
        reads.incrementAndGet();
        return rows.getOrDefault(row, 0L);
    }

    public Map<String, Long> all() {
        return Map.copyOf(rows);
    }
}
