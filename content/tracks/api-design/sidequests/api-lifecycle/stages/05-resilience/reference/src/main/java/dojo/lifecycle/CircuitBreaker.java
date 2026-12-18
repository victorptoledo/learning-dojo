package dojo.lifecycle;

import java.util.ArrayDeque;
import java.util.Deque;

/** Stops calling a dependency that keeps failing, and tests it again carefully. Time is in seconds. */
public final class CircuitBreaker {

    public enum State { CLOSED, OPEN, HALF_OPEN }

    private final int window;
    private final double failureRate;
    private final int minimumCalls;
    private final long openSeconds;
    private final int trials;

    private final Deque<Boolean> outcomes = new ArrayDeque<>();
    private State state = State.CLOSED;
    private long openedAt;
    private int trialsAllowed;
    private int trialsSucceeded;

    public CircuitBreaker(int window, double failureRate, int minimumCalls, long openSeconds, int trials) {
        this.window = window;
        this.failureRate = failureRate;
        this.minimumCalls = minimumCalls;
        this.openSeconds = openSeconds;
        this.trials = trials;
    }

    public State state(long now) {
        if (state == State.OPEN && now >= openedAt + openSeconds) {
            state = State.HALF_OPEN;
            trialsAllowed = 0;
            trialsSucceeded = 0;
        }
        return state;
    }

    public boolean allow(long now) {
        return switch (state(now)) {
            case CLOSED -> true;
            case OPEN -> false;
            case HALF_OPEN -> {
                if (trialsAllowed < trials) {
                    trialsAllowed++;
                    yield true;
                }
                yield false;
            }
        };
    }

    public void record(boolean success, long now) {
        switch (state(now)) {
            case CLOSED -> {
                outcomes.addLast(success);
                if (outcomes.size() > window) {
                    outcomes.removeFirst();
                }
                long failures = outcomes.stream().filter(ok -> !ok).count();
                if (outcomes.size() >= minimumCalls && (double) failures / outcomes.size() >= failureRate) {
                    open(now);
                }
            }
            case HALF_OPEN -> {
                if (!success) {
                    open(now);
                } else if (++trialsSucceeded >= trials) {
                    state = State.CLOSED;
                    outcomes.clear();
                }
            }
            case OPEN -> { }
        }
    }

    private void open(long now) {
        state = State.OPEN;
        openedAt = now;
    }
}
