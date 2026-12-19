package dojo.lifecycle;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.util.Collection;
import java.util.List;
import java.util.Map;

/** An API catalogue, its scorecard and the time a new consumer needs to succeed. See README.md. */
public final class Catalogue {

    public enum Maturity { EXPERIMENTAL, BETA, STABLE, DEPRECATED }

    public record Api(String name, String owner, String contact, Maturity maturity, LocalDate since,
                      boolean contractPublished, List<String> consumers) {}

    public record KeyIssued(String consumer, Instant at) {}

    public record Call(String consumer, Instant at, int status) {}

    public static final int MAX_EXPERIMENTAL_DAYS = 90;

    private Catalogue() {}

    public static List<String> scorecard(List<Api> apis, LocalDate today) {
        throw new UnsupportedOperationException("todo: write scorecard");
    }

    public static Map<String, Duration> timeToFirstCall(List<KeyIssued> keys, List<Call> calls) {
        throw new UnsupportedOperationException("todo: write timeToFirstCall");
    }

    public static Duration percentile(Collection<Duration> values, int p) {
        throw new UnsupportedOperationException("todo: write percentile");
    }
}
