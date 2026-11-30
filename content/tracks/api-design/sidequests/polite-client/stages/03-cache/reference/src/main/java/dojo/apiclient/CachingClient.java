package dojo.apiclient;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** A private HTTP cache in front of a transport: freshness, revalidation and invalidation. See README.md. */
public final class CachingClient implements Transport {

    private static final Pattern MAX_AGE = Pattern.compile("(?:^|,)\\s*max-age\\s*=\\s*\"?(\\d+)\"?\\s*(?:,|$)");

    private record Stored(Response response, Instant storedAt, Duration lifetime) {}

    private final Transport transport;
    private final Clock clock;
    private final Map<String, Stored> stored = new HashMap<>();

    public CachingClient(Transport transport, Clock clock) {
        this.transport = transport;
        this.clock = clock;
    }

    @Override
    public Response send(Request request) {
        if (!request.method().equals("GET")) {
            Response response = transport.send(request);
            if (response.status() >= 200 && response.status() < 300 || response.status() == 404) {
                stored.remove(request.uri());
            }
            return response;
        }
        Stored entry = stored.get(request.uri());
        Instant now = clock.instant();
        if (entry != null && now.isBefore(entry.storedAt().plus(entry.lifetime()))) {
            return entry.response();
        }
        Optional<String> etag = entry == null ? Optional.empty() : entry.response().header("ETag");
        Request sent = etag.map(tag -> request.withHeader("If-None-Match", tag)).orElse(request);
        Response response = transport.send(sent);
        if (response.status() == 304 && entry != null) {
            Response refreshed = entry.response();
            for (Map.Entry<String, String> header : response.headers().entrySet()) {
                refreshed = refreshed.withHeader(header.getKey(), header.getValue());
            }
            keep(request.uri(), refreshed);
            return refreshed;
        }
        if (response.status() == 200) {
            keep(request.uri(), response);
        } else {
            stored.remove(request.uri());
        }
        return response;
    }

    private void keep(String uri, Response response) {
        String control = response.header("Cache-Control").orElse("").toLowerCase(Locale.ROOT);
        if (directive(control, "no-store")) {
            stored.remove(uri);
            return;
        }
        Duration lifetime = Duration.ZERO;
        Matcher matcher = MAX_AGE.matcher(control);
        if (!directive(control, "no-cache") && matcher.find()) {
            long age = response.header("Age").filter(value -> value.strip().matches("\\d{1,9}"))
                    .map(value -> Long.parseLong(value.strip())).orElse(0L);
            lifetime = Duration.ofSeconds(Math.max(0, Long.parseLong(matcher.group(1)) - age));
        }
        if (lifetime.isZero() && response.header("ETag").isEmpty()) {
            stored.remove(uri);
            return;
        }
        stored.put(uri, new Stored(response, clock.instant(), lifetime));
    }

    private static boolean directive(String control, String name) {
        for (String part : control.split(",")) {
            String token = part.strip();
            if (token.equals(name) || token.startsWith(name + "=")) {
                return true;
            }
        }
        return false;
    }
}
