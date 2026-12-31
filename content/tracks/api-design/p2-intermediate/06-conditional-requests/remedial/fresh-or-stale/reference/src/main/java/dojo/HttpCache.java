package dojo;

import java.time.Clock;
import java.time.Instant;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/** Keeps answers and asks only when it has to. */
public class HttpCache {
    private record Copy(Response response, Instant freshUntil) {}

    private final Server server;
    private final Clock clock;
    private final Map<String, Copy> copies = new HashMap<>();

    public HttpCache(Server server, Clock clock) {
        this.server = server;
        this.clock = clock;
    }

    public Response get(String url) {
        Copy copy = copies.get(url);
        if (copy != null && clock.instant().isBefore(copy.freshUntil())) {
            return copy.response();
        }
        String etag = copy == null ? null : copy.response().headers().get("etag");
        Response answer = server.get(url, etag == null ? Map.of() : Map.of("if-none-match", etag));
        if (answer.status() == 304 && copy != null) {
            Map<String, String> headers = new HashMap<>(copy.response().headers());
            headers.putAll(answer.headers());
            answer = new Response(200, Map.copyOf(headers), copy.response().body());
        }
        switch (answer.status()) {
            case 200 -> keep(url, answer);
            case 404, 410 -> copies.remove(url);
            default -> { }
        }
        return answer;
    }

    private void keep(String url, Response answer) {
        Map<String, String> rules = new HashMap<>();
        for (String rule : answer.headers().getOrDefault("cache-control", "").toLowerCase(Locale.ROOT).split(",")) {
            String[] parts = rule.strip().split("=", 2);
            rules.put(parts[0], parts.length == 2 ? parts[1] : "");
        }
        if (rules.containsKey("no-store")) {
            copies.remove(url);
            return;
        }
        long seconds = rules.containsKey("no-cache") ? 0 : number(rules.get("max-age")) - number(answer.headers().get("age"));
        copies.put(url, new Copy(answer, clock.instant().plusSeconds(seconds)));
    }

    private static long number(String text) {
        return text != null && text.matches("[0-9]{1,9}") ? Long.parseLong(text) : 0;
    }
}
