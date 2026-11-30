package dojo.overload;

import java.time.Clock;
import java.util.HashMap;
import java.util.Map;

/** Decides which requests the service takes in. See README.md. */
public final class AdmissionControl {

    private final Clock clock;
    private final int capacity;
    private final Map<String, Integer> bulkheads;
    private final Map<String, Integer> busy = new HashMap<>();
    private int inFlight;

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
                if (inFlight >= capacity) {
                    throw new Rejected("at capacity");
                }
            }
            case NORMAL -> {
                if (inFlight * 10 >= capacity * 8) {
                    throw new Rejected("shed NORMAL");
                }
            }
            case BATCH -> {
                if (inFlight * 2 >= capacity) {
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

        private void release() {
            if (closed) {
                return;
            }
            closed = true;
            inFlight--;
            busy.merge(dependency, -1, Integer::sum);
        }
    }
}
