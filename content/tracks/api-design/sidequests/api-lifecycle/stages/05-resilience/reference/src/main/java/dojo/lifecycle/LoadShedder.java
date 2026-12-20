package dojo.lifecycle;

import java.util.Map;

/** Under overload, refuse the least important work first, with an answer clients can act on. */
public final class LoadShedder {

    public enum Priority { CRITICAL, DEFAULT, SHEDDABLE }

    private final int capacity;
    private int inFlight;

    public LoadShedder(int capacity) {
        if (capacity < 1) {
            throw new IllegalArgumentException("capacity must be positive");
        }
        this.capacity = capacity;
    }

    public int limit(Priority priority) {
        return switch (priority) {
            case CRITICAL -> capacity;
            case DEFAULT -> capacity * 9 / 10;
            case SHEDDABLE -> capacity / 2;
        };
    }

    /** null when admitted (call release() when done), otherwise the 503 to send back. */
    public Response admit(Priority priority) {
        if (inFlight < limit(priority)) {
            inFlight++;
            return null;
        }
        return new Response(503, Map.of("Retry-After", priority == Priority.SHEDDABLE ? "30" : "5",
                "Content-Type", "application/problem+json"),
                "{\"type\":\"about:blank\",\"title\":\"Service Unavailable\",\"status\":503,\"detail\":\"Overloaded: "
                        + priority.name().toLowerCase() + " requests are being shed\"}");
    }

    public void release() {
        if (inFlight == 0) {
            throw new IllegalStateException("nothing in flight");
        }
        inFlight--;
    }

    public int inFlight() {
        return inFlight;
    }
}
