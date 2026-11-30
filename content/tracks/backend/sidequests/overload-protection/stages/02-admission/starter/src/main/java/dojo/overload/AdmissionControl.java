package dojo.overload;

import java.time.Clock;
import java.util.Map;

/** Decides which requests the service takes in. See README.md. */
public final class AdmissionControl {

    private final Clock clock;
    private final int capacity;
    private final Map<String, Integer> bulkheads;

    /** {@code capacity}: requests in flight in the whole service; {@code bulkheads}: the most in flight per dependency. */
    public AdmissionControl(Clock clock, int capacity, Map<String, Integer> bulkheads) {
        this.clock = clock;
        this.capacity = capacity;
        this.bulkheads = Map.copyOf(bulkheads);
    }

    public Permit enter(String dependency) {
        return enter(dependency, Priority.NORMAL);
    }

    public Permit enter(String dependency, Priority priority) {
        throw new UnsupportedOperationException("todo: write enter");
    }

    public int inFlight() {
        throw new UnsupportedOperationException("todo: write inFlight");
    }

    public int inFlight(String dependency) {
        throw new UnsupportedOperationException("todo: write inFlight");
    }
}
