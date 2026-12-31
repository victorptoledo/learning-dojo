package dojo;

import dojo.Action.Kind;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;

/** Decides what to do with an answer. */
public class Client {
    private static final Set<String> IDEMPOTENT = Set.of("GET", "HEAD", "OPTIONS", "TRACE", "PUT", "DELETE");

    public static Action next(String method, int status, Map<String, String> headers) {
        Map<String, String> byName = new TreeMap<>(String.CASE_INSENSITIVE_ORDER);
        byName.putAll(headers);
        String location = byName.get("Location");
        return switch (status) {
            case 201 -> new Action(Kind.DONE, location == null ? "" : location);
            case 304 -> new Action(Kind.USE_COPY, "");
            case 301, 302, 303, 307, 308 -> location == null
                    ? new Action(Kind.GIVE_UP, "")
                    : new Action(Kind.FOLLOW, redirected(method, status) + " " + location);
            case 401 -> new Action(Kind.LOG_IN, "");
            case 429, 503 -> new Action(Kind.RETRY, seconds(byName.get("Retry-After")));
            case 408, 500, 502, 504 -> IDEMPOTENT.contains(method) ? new Action(Kind.RETRY, "1") : new Action(Kind.ASK, "");
            default -> new Action(status >= 200 && status < 300 ? Kind.DONE : Kind.GIVE_UP, "");
        };
    }

    private static String redirected(String method, int status) {
        boolean toGet = switch (status) {
            case 303 -> !method.equals("HEAD");
            case 301, 302 -> method.equals("POST");
            default -> false;
        };
        return toGet ? "GET" : method;
    }

    private static String seconds(String retryAfter) {
        return retryAfter != null && retryAfter.matches("[0-9]+") ? retryAfter : "1";
    }
}
