package dojo.overload;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Deque;

/** Retries allowed as a share of recent traffic, so they cannot multiply an outage. See README.md. */
public final class RetryBudget {

    public static final Duration WINDOW = Duration.ofSeconds(10);
    public static final int PERCENT = 10;
    public static final int MIN_RETRIES = 3;

    private final Clock clock;
    private final Deque<Instant> requests = new ArrayDeque<>();
    private final Deque<Instant> retries = new ArrayDeque<>();

    public RetryBudget(Clock clock) {
        this.clock = clock;
    }

    public synchronized void request() {
        Instant now = clock.instant();
        prune(now);
        requests.addLast(now);
    }

    public synchronized boolean tryRetry() {
        Instant now = clock.instant();
        prune(now);
        int spent = retries.size();
        if (spent >= MIN_RETRIES && (spent + 1) * 100L > (long) requests.size() * PERCENT) {
            return false;
        }
        retries.addLast(now);
        return true;
    }

    public synchronized boolean tryRetry(Deadline deadline, Duration callTimeout) {
        try {
            deadline.forCall(callTimeout);
        } catch (Rejected tooLate) {
            return false;
        }
        return tryRetry();
    }

    private void prune(Instant now) {
        Instant oldest = now.minus(WINDOW);
        while (!requests.isEmpty() && !requests.peekFirst().isAfter(oldest)) {
            requests.removeFirst();
        }
        while (!retries.isEmpty() && !retries.peekFirst().isAfter(oldest)) {
            retries.removeFirst();
        }
    }
}
