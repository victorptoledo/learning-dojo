package dojo.webhooks;

import java.io.UncheckedIOException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** Delivers events to endpoints with retries, a dead-letter list and endpoints that switch themselves off. */
public final class Dispatcher {

    /** Seconds to wait before attempt 2, 3, ...: there are as many attempts as entries plus one. */
    public static final long[] RETRY_DELAYS = {60, 300, 1800, 7200};
    public static final int DISABLE_AFTER = 3;

    private record Pending(Endpoint endpoint, Event event, int attempts, long due, long order) {}

    private final Sender sender;
    private final List<Pending> queue = new ArrayList<>();
    private final List<Attempt> attempts = new ArrayList<>();
    private final List<String> deadLetters = new ArrayList<>();
    private final Set<String> disabled = new HashSet<>();
    private final Map<String, Integer> failuresInARow = new HashMap<>();
    private long order;

    public Dispatcher(Sender sender) {
        this.sender = sender;
    }

    public void enqueue(Endpoint endpoint, Event event, long now) {
        if (disabled.contains(endpoint.url())) {
            deadLetters.add(endpoint.url() + " " + event.id() + " disabled");
            return;
        }
        queue.add(new Pending(endpoint, event, 0, now, order++));
    }

    public void tick(long now) {
        List<Pending> due = queue.stream()
                .filter(p -> p.due() <= now)
                .sorted(Comparator.comparingLong(Pending::due).thenComparingLong(Pending::order))
                .toList();
        queue.removeAll(due);
        for (Pending pending : due) {
            String url = pending.endpoint().url();
            if (disabled.contains(url)) {
                deadLetters.add(url + " " + pending.event().id() + " disabled");
                continue;
            }
            int attempt = pending.attempts() + 1;
            String outcome = send(pending, now);
            attempts.add(new Attempt(url, pending.event().id(), now, attempt, outcome));
            if (outcome.equals("delivered")) {
                failuresInARow.put(url, 0);
            } else if (outcome.equals("gone")) {
                dead(url, pending, "gone");
                disable(url);
            } else if (outcome.startsWith("rejected")) {
                dead(url, pending, outcome);
            } else if (attempt > RETRY_DELAYS.length) {
                dead(url, pending, "exhausted");
            } else {
                queue.add(new Pending(pending.endpoint(), pending.event(), attempt, now + RETRY_DELAYS[attempt - 1], pending.order()));
            }
        }
    }

    private String send(Pending pending, long now) {
        Map<String, String> headers = new LinkedHashMap<>();
        headers.put("Content-Type", "application/json");
        headers.put("Webhook-Id", pending.event().id());
        headers.put("Webhook-Signature", Signature.sign(pending.endpoint().secret(), now, pending.event().body()));
        int status;
        try {
            status = sender.post(pending.endpoint().url(), headers, pending.event().body());
        } catch (UncheckedIOException e) {
            return "network error";
        }
        if (status >= 200 && status < 300) {
            return "delivered";
        }
        if (status == 410) {
            return "gone";
        }
        if (status >= 400 && status < 500 && status != 408 && status != 429) {
            return "rejected " + status;
        }
        return "failed " + status;
    }

    private void dead(String url, Pending pending, String reason) {
        deadLetters.add(url + " " + pending.event().id() + " " + reason);
        int failures = failuresInARow.merge(url, 1, Integer::sum);
        if (failures >= DISABLE_AFTER) {
            disable(url);
        }
    }

    private void disable(String url) {
        disabled.add(url);
    }

    public List<Attempt> attempts() {
        return List.copyOf(attempts);
    }

    public List<String> deadLetters() {
        return List.copyOf(deadLetters);
    }

    public boolean disabled(String url) {
        return disabled.contains(url);
    }

    public int pending() {
        return queue.size();
    }
}
