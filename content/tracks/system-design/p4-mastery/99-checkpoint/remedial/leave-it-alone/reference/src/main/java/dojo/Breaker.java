package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Collections;
import java.util.Deque;
import java.util.function.Supplier;

/** A fuse in front of a service that can fail. */
public class Breaker {
    public enum State {
        CLOSED,
        OPEN,
        HALF_OPEN
    }

    private final int calls;
    private final double failRate;
    private final Duration rest;
    private final Clock clock;
    /** true is a failure. */
    private final Deque<Boolean> last = new ArrayDeque<>();
    /** null while the breaker is closed. */
    private Instant restUntil;
    private boolean trial;

    public Breaker(int calls, double failRate, Duration rest, Clock clock) {
        this.calls = calls;
        this.failRate = failRate;
        this.rest = rest;
        this.clock = clock;
    }

    public <T> T call(Supplier<T> action, Supplier<T> fallback) {
        State before = enter();
        if (before == State.OPEN) {
            return fallback.get();
        }
        T result;
        try {
            result = action.get();
        } catch (IllegalArgumentException e) {
            leave(before, false);
            throw e;
        } catch (RuntimeException e) {
            leave(before, true);
            return fallback.get();
        } catch (Error e) {
            leave(before, true);
            throw e;
        }
        leave(before, false);
        return result;
    }

    /** Says how this call may go. HALF_OPEN means: it is the trial. */
    private synchronized State enter() {
        State now = state();
        if (now == State.HALF_OPEN) {
            if (trial) {
                return State.OPEN;
            }
            trial = true;
        }
        return now;
    }

    private synchronized void leave(State before, boolean failed) {
        if (before == State.HALF_OPEN) {
            trial = false;
            last.clear();
            restUntil = failed ? clock.instant().plus(rest) : null;
            return;
        }
        if (restUntil != null) {
            return; // it opened while this call was on its way
        }
        last.addLast(failed);
        if (last.size() > calls) {
            last.removeFirst();
        }
        if (last.size() == calls && Collections.frequency(last, true) >= failRate * calls) {
            restUntil = clock.instant().plus(rest);
        }
    }

    public synchronized State state() {
        if (restUntil == null) {
            return State.CLOSED;
        }
        return clock.instant().isBefore(restUntil) ? State.OPEN : State.HALF_OPEN;
    }
}
