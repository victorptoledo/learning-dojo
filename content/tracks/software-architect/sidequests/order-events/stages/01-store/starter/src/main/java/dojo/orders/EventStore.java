package dojo.orders;

import java.util.List;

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

    public int version(String streamId) {
        throw new UnsupportedOperationException("todo: write version");
    }

    public int append(String streamId, int expectedVersion, List<OrderEvent> events) {
        throw new UnsupportedOperationException("todo: write append");
    }

    public List<OrderEvent> load(String streamId, int afterVersion) {
        throw new UnsupportedOperationException("todo: write load");
    }

    public List<StoredEvent> readAll(long afterPosition) {
        throw new UnsupportedOperationException("todo: write readAll");
    }
}
