package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.Map;

/** Allows so many requests in every window of time. */
public class Limiter {
    private final int limit;
    private final Duration window;
    private final Clock clock;
    /** For each client, when its allowed requests leave the window. */
    private final Map<String, Deque<Instant>> leaving = new HashMap<>();

    public Limiter(int limit, Duration window, Clock clock) {
        this.limit = limit;
        this.window = window;
        this.clock = clock;
    }

    public synchronized Answer check(String client) {
        Instant now = clock.instant();
        Deque<Instant> requests = leaving.computeIfAbsent(client, c -> new ArrayDeque<>());
        forget(requests, now);
        boolean allowed = requests.size() < limit;
        if (allowed) {
            requests.addLast(now.plus(window));
        }
        Duration wait = requests.isEmpty() ? window : Duration.between(now, requests.getFirst());
        String seconds = Long.toString(wait.plusSeconds(1).minusNanos(1).toSeconds());
        Map<String, String> headers = new HashMap<>();
        headers.put("ratelimit-limit", Integer.toString(limit));
        headers.put("ratelimit-remaining", Integer.toString(limit - requests.size()));
        headers.put("ratelimit-reset", seconds);
        if (!allowed) {
            headers.put("retry-after", seconds);
        }
        return new Answer(allowed ? 200 : 429, headers);
    }

    private static void forget(Deque<Instant> requests, Instant now) {
        while (!requests.isEmpty() && !requests.getFirst().isAfter(now)) {
            requests.removeFirst();
        }
    }

    public synchronized int clients() {
        return leaving.size();
    }

    /** Forgets clients that have nothing in the window. */
    public synchronized void cleanUp() {
        Instant now = clock.instant();
        leaving.values().removeIf(requests -> {
            forget(requests, now);
            return requests.isEmpty();
        });
    }
}
