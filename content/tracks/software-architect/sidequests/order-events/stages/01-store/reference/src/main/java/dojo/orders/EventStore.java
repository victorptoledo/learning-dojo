package dojo.orders;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** An append-only log of events, one stream per aggregate, with optimistic concurrency. See README.md. */
public final class EventStore {

    public record StoredEvent(String streamId, int version, long position, OrderEvent event) {}

    public static final class ConcurrencyException extends RuntimeException {
        public ConcurrencyException(String message) {
            super(message);
        }
    }

    /** How many events have been read back by load, for tests and for you. */
    public int eventsRead;

    private final List<StoredEvent> log = new ArrayList<>();
    private final Map<String, Integer> versions = new HashMap<>();

    public int version(String streamId) {
        return versions.getOrDefault(streamId, 0);
    }

    public int append(String streamId, int expectedVersion, List<OrderEvent> events) {
        int current = version(streamId);
        if (current != expectedVersion) {
            throw new ConcurrencyException(streamId + " is at version " + current + ", not " + expectedVersion);
        }
        for (OrderEvent event : events) {
            if (!event.orderId().equals(streamId)) {
                throw new IllegalArgumentException("event for " + event.orderId() + " in stream " + streamId);
            }
        }
        for (OrderEvent event : events) {
            current++;
            log.add(new StoredEvent(streamId, current, log.size() + 1, event));
        }
        versions.put(streamId, current);
        return current;
    }

    public List<OrderEvent> load(String streamId, int afterVersion) {
        List<OrderEvent> events = log.stream()
                .filter(e -> e.streamId().equals(streamId) && e.version() > afterVersion)
                .map(StoredEvent::event)
                .toList();
        eventsRead += events.size();
        return events;
    }

    public List<StoredEvent> readAll(long afterPosition) {
        return log.stream().filter(e -> e.position() > afterPosition).toList();
    }
}
