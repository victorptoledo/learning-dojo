package dojo.overload;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.Map;

/** Decides which requests the service takes in. See README.md. */
public final class AdmissionControl {

    public static final Duration TARGET_LATENCY = Duration.ofMillis(250);
    public static final Duration COOLDOWN = Duration.ofSeconds(1);

    private final Clock clock;
    private final int capacity;
    private final Map<String, Integer> bulkheads;
    private final Map<String, Integer> busy = new HashMap<>();
    private int inFlight;
    private int limit;
    private int successes;
    private Instant lastDecrease;

    /** {@code capacity}: requests in flight in the whole service; {@code bulkheads}: the most in flight per dependency. */
    public AdmissionControl(Clock clock, int capacity, Map<String, Integer> bulkheads) {
        if (capacity < 1) {
            throw new IllegalArgumentException("capacity must be at least 1");
        }
        if (bulkheads.values().stream().anyMatch(max -> max < 1)) {
            throw new IllegalArgumentException("a bulkhead must allow at least 1");
        }
        this.clock = clock;
        this.capacity = capacity;
        this.bulkheads = Map.copyOf(bulkheads);
        this.limit = capacity;
    }

    public Permit enter(String dependency) {
        return enter(dependency, Priority.NORMAL);
    }

    public synchronized Permit enter(String dependency, Priority priority) {
        Integer max = bulkheads.get(dependency);
        if (max == null) {
            throw new IllegalArgumentException("unknown dependency: " + dependency);
        }
        switch (priority) {
            case CRITICAL -> {
                if (inFlight >= limit) {
                    throw new Rejected("at capacity");
                }
            }
            case NORMAL -> {
                if (inFlight * 10 >= limit * 8) {
                    throw new Rejected("shed NORMAL");
                }
            }
            case BATCH -> {
                if (inFlight * 2 >= limit) {
                    throw new Rejected("shed BATCH");
                }
            }
        }
        int used = busy.getOrDefault(dependency, 0);
        if (used >= max) {
            throw new Rejected("bulkhead full: " + dependency);
        }
        busy.put(dependency, used + 1);
        inFlight++;
        return new Slot(dependency);
    }

    public synchronized int inFlight() {
        return inFlight;
    }

    public synchronized int inFlight(String dependency) {
        return busy.getOrDefault(dependency, 0);
    }

    public synchronized int limit() {
        return limit;
    }

    private void adapt(Duration latency, boolean ok) {
        if (!ok || latency.compareTo(TARGET_LATENCY) > 0) {
            Instant now = clock.instant();
            if (lastDecrease == null || !now.isBefore(lastDecrease.plus(COOLDOWN))) {
                limit = Math.max(1, limit / 2);
                lastDecrease = now;
            }
            successes = 0;
            return;
        }
        successes++;
        if (successes >= limit) {
            limit = Math.min(capacity, limit + 1);
            successes = 0;
        }
    }

    private final class Slot implements Permit {
        private final String dependency;
        private boolean closed;

        Slot(String dependency) {
            this.dependency = dependency;
        }

        @Override
        public void close() {
            synchronized (AdmissionControl.this) {
                release();
            }
        }

        @Override
        public void record(Duration latency, boolean ok) {
            synchronized (AdmissionControl.this) {
                if (release()) {
                    adapt(latency, ok);
                }
            }
        }

        private boolean release() {
            if (closed) {
                return false;
            }
            closed = true;
            inFlight--;
            busy.merge(dependency, -1, Integer::sum);
            return true;
        }
    }
}
