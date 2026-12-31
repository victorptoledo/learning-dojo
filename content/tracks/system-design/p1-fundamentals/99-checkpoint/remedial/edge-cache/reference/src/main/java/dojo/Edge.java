package dojo;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.Map;

/** A server of a CDN, near the visitors. */
public class Edge {
    private static final Duration GRACE = Duration.ofHours(1);

    public enum Source {
        HIT,
        MISS,
        STALE
    }

    public record Reply(String body, Source source) {}

    private record Copy(Origin.Answer answer, Instant goodUntil) {}

    private final Origin origin;
    private final Clock clock;
    private final Map<String, Copy> copies = new HashMap<>();
    private int replies;
    private int fromHere;

    public Edge(Origin origin, Clock clock) {
        this.origin = origin;
        this.clock = clock;
    }

    public Reply get(String path) {
        Instant now = clock.instant();
        Copy copy = copies.get(path);
        if (copy != null && now.isBefore(copy.goodUntil())) {
            return reply(copy.answer(), Source.HIT);
        }
        Origin.Answer answer;
        try {
            answer = origin.fetch(path);
        } catch (RuntimeException e) {
            if (copy != null && now.isBefore(copy.goodUntil().plus(GRACE))) {
                return reply(copy.answer(), Source.STALE);
            }
            throw e;
        }
        if (answer.maxAge() > 0) {
            copies.put(path, new Copy(answer, now.plusSeconds(answer.maxAge())));
        } else {
            copies.remove(path);
        }
        return reply(answer, Source.MISS);
    }

    private Reply reply(Origin.Answer answer, Source source) {
        replies++;
        if (source != Source.MISS) {
            fromHere++;
        }
        return new Reply(answer.body(), source);
    }

    /** Throws away all copies with the tag. */
    public int purge(String tag) {
        int before = copies.size();
        copies.values().removeIf(copy -> copy.answer().tags().contains(tag));
        return before - copies.size();
    }

    public double hitRatio() {
        return replies == 0 ? 0 : (double) fromHere / replies;
    }
}
