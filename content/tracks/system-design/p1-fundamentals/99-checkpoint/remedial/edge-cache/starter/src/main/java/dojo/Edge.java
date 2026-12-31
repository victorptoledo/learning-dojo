package dojo;

import java.time.Clock;

/** A server of a CDN, near the visitors. */
public class Edge {
    public enum Source {
        HIT,
        MISS,
        STALE
    }

    public record Reply(String body, Source source) {}

    public Edge(Origin origin, Clock clock) {
        // todo
    }

    public Reply get(String path) {
        throw new UnsupportedOperationException("todo get");
    }

    /** Throws away all copies with the tag. */
    public int purge(String tag) {
        throw new UnsupportedOperationException("todo purge");
    }

    public double hitRatio() {
        throw new UnsupportedOperationException("todo hitRatio");
    }
}
