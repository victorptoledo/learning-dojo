package dojo;

/** Given: where accepted events are stored. There is no implementation here: mock it. */
public interface EventLog {
    boolean seen(String eventId);

    void record(String eventId, String payload);
}
