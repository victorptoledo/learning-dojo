package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** A queue that gives a job again when nobody finishes it. */
public class JobQueue {
    private static final class Entry {
        final String body;
        int attempts;
        String receipt;
        Instant hiddenUntil = Instant.MIN;

        Entry(String body) {
            this.body = body;
        }
    }

    private final Duration hidden;
    private final int tries;
    private final Clock clock;
    private final List<Entry> entries = new ArrayList<>();
    private final List<String> dead = new ArrayList<>();

    public JobQueue(Duration hidden, int tries, Clock clock) {
        this.hidden = hidden;
        this.tries = tries;
        this.clock = clock;
    }

    public synchronized void send(String body) {
        entries.add(new Entry(body));
    }

    private boolean visible(Entry entry) {
        return !clock.instant().isBefore(entry.hiddenUntil);
    }

    private void bury() {
        entries.stream()
                .filter(entry -> visible(entry) && entry.attempts >= tries)
                .sorted(Comparator.comparing(entry -> entry.hiddenUntil))
                .forEach(entry -> dead.add(entry.body));
        entries.removeIf(entry -> visible(entry) && entry.attempts >= tries);
    }

    public synchronized Optional<Job> receive() {
        bury();
        return entries.stream().filter(this::visible).findFirst().map(entry -> {
            entry.attempts++;
            entry.receipt = UUID.randomUUID().toString();
            entry.hiddenUntil = clock.instant().plus(hidden);
            return new Job(entry.body, entry.attempts, entry.receipt);
        });
    }

    private Optional<Entry> held(String receipt) {
        return entries.stream().filter(entry -> receipt.equals(entry.receipt) && !visible(entry)).findFirst();
    }

    public synchronized boolean done(String receipt) {
        return held(receipt).map(entries::remove).orElse(false);
    }

    public synchronized boolean extend(String receipt, Duration more) {
        Optional<Entry> entry = held(receipt);
        entry.ifPresent(e -> e.hiddenUntil = clock.instant().plus(more));
        return entry.isPresent();
    }

    public synchronized boolean giveUp(String receipt) {
        return extend(receipt, Duration.ZERO);
    }

    public synchronized List<String> dead() {
        bury();
        return List.copyOf(dead);
    }
}
