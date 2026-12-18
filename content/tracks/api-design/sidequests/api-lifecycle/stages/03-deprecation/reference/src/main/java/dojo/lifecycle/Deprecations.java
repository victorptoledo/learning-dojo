package dojo.lifecycle;

import java.time.Duration;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeSet;

/** Retiring an operation in public: headers, brownouts, 410 Gone, and knowing who still calls it. */
public final class Deprecations {

    private record Notice(Instant deprecatedAt, Instant sunset, String link) {}

    private record Call(String client, String operation, Instant at) {}

    private record Brownout(Instant start, Instant end) {}

    private final Map<String, Notice> notices = new HashMap<>();
    private final Map<String, List<Brownout>> brownouts = new HashMap<>();
    private final List<Call> calls = new ArrayList<>();

    public void deprecate(String operation, Instant deprecatedAt, Instant sunset, String link) {
        if (!sunset.isAfter(deprecatedAt)) {
            throw new IllegalArgumentException("the sunset must come after the deprecation");
        }
        notices.put(operation, new Notice(deprecatedAt, sunset, link));
    }

    public Map<String, String> headers(String operation) {
        Notice notice = notices.get(operation);
        if (notice == null) {
            return Map.of();
        }
        Map<String, String> headers = new LinkedHashMap<>();
        headers.put("Deprecation", "@" + notice.deprecatedAt().getEpochSecond());
        headers.put("Sunset", DateTimeFormatter.RFC_1123_DATE_TIME.format(notice.sunset().atOffset(ZoneOffset.UTC)));
        headers.put("Link", "<" + notice.link() + ">; rel=\"deprecation\"");
        return headers;
    }

    public void brownout(String operation, Instant start, Duration length) {
        if (!notices.containsKey(operation)) {
            throw new IllegalStateException(operation + " is not deprecated");
        }
        brownouts.computeIfAbsent(operation, k -> new ArrayList<>()).add(new Brownout(start, start.plus(length)));
    }

    /** The status to answer a call with at `now`, recording the call. */
    public int respond(String client, String operation, Instant now) {
        calls.add(new Call(client, operation, now));
        Notice notice = notices.get(operation);
        if (notice == null) {
            return 200;
        }
        if (!now.isBefore(notice.sunset())) {
            return 410;
        }
        for (Brownout b : brownouts.getOrDefault(operation, List.of())) {
            if (!now.isBefore(b.start()) && now.isBefore(b.end())) {
                return 410;
            }
        }
        return 200;
    }

    public List<String> stillUsing(String operation, Instant since) {
        TreeSet<String> clients = new TreeSet<>();
        for (Call call : calls) {
            if (call.operation().equals(operation) && !call.at().isBefore(since)) {
                clients.add(call.client());
            }
        }
        return List.copyOf(clients);
    }

    public boolean readyToRemove(String operation, Instant now, Duration quiet) {
        return notices.containsKey(operation) && stillUsing(operation, now.minus(quiet)).isEmpty();
    }
}
