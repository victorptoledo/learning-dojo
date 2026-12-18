package dojo.lifecycle;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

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
        List<String> findings = new ArrayList<>();
        for (Api api : apis.stream().sorted(Comparator.comparing(Api::name)).toList()) {
            String name = api.name();
            if (api.owner() == null || api.owner().isBlank()) {
                findings.add(name + ": no owning team");
            }
            if (api.contact() == null || api.contact().isBlank()) {
                findings.add(name + ": no contact");
            }
            if (!api.contractPublished() && api.maturity() != Maturity.EXPERIMENTAL) {
                findings.add(name + ": " + api.maturity() + " without a published contract");
            }
            long days = ChronoUnit.DAYS.between(api.since(), today);
            if (api.maturity() == Maturity.EXPERIMENTAL && days > MAX_EXPERIMENTAL_DAYS) {
                findings.add(name + ": experimental for " + days + " days (promote it or remove it)");
            }
            if (api.maturity() == Maturity.DEPRECATED && !api.consumers().isEmpty()) {
                findings.add(name + ": deprecated but still used by "
                        + String.join(", ", api.consumers().stream().sorted().distinct().toList()));
            }
        }
        return findings;
    }

    public static Map<String, Duration> timeToFirstCall(List<KeyIssued> keys, List<Call> calls) {
        Map<String, Instant> issued = new TreeMap<>();
        for (KeyIssued key : keys) {
            issued.merge(key.consumer(), key.at(), (a, b) -> a.isBefore(b) ? a : b);
        }
        Map<String, Duration> result = new TreeMap<>();
        for (Call call : calls) {
            Instant start = issued.get(call.consumer());
            if (start == null || call.status() < 200 || call.status() > 299 || call.at().isBefore(start)) {
                continue;
            }
            result.merge(call.consumer(), Duration.between(start, call.at()), (a, b) -> a.compareTo(b) <= 0 ? a : b);
        }
        return result;
    }

    public static Duration percentile(Collection<Duration> values, int p) {
        if (values.isEmpty() || p < 1 || p > 100) {
            throw new IllegalArgumentException("need values and a percentile from 1 to 100");
        }
        List<Duration> sorted = values.stream().sorted().toList();
        int rank = (p * sorted.size() + 99) / 100;
        return sorted.get(rank - 1);
    }
}
