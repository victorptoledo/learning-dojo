package dojo.webhooks;

import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.SequencedSet;

/** The receiving side: deliveries come at least once and in any order; apply each change once, never backwards. */
public final class Receiver {

    public enum Outcome { APPLIED, DUPLICATE, STALE }

    private final int rememberIds;
    private final SequencedSet<String> seen = new LinkedHashSet<>();
    private final Map<String, Long> versions = new HashMap<>();
    private final Map<String, String> state = new HashMap<>();

    public Receiver(int rememberIds) {
        if (rememberIds < 1) {
            throw new IllegalArgumentException("remember at least one id");
        }
        this.rememberIds = rememberIds;
    }

    public Outcome receive(Delivery delivery) {
        if (seen.contains(delivery.eventId())) {
            return Outcome.DUPLICATE;
        }
        remember(delivery.eventId());
        Long applied = versions.get(delivery.resource());
        if (applied != null && delivery.version() <= applied) {
            return Outcome.STALE;
        }
        versions.put(delivery.resource(), delivery.version());
        state.put(delivery.resource(), delivery.body());
        return Outcome.APPLIED;
    }

    private void remember(String id) {
        seen.addLast(id);
        while (seen.size() > rememberIds) {
            seen.removeFirst();
        }
    }

    public Map<String, String> state() {
        return Map.copyOf(state);
    }
}
