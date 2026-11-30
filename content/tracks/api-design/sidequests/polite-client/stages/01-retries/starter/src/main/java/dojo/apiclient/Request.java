package dojo.apiclient;

import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;

/** An HTTP request. Header names are kept as given; {@link #header} looks them up ignoring case. */
public record Request(String method, String uri, Map<String, String> headers, String body) {

    public Request {
        headers = Map.copyOf(headers);
    }

    public static Request get(String uri) {
        return new Request("GET", uri, Map.of(), "");
    }

    public Optional<String> header(String name) {
        return headers.entrySet().stream()
                .filter(e -> e.getKey().toLowerCase(Locale.ROOT).equals(name.toLowerCase(Locale.ROOT)))
                .map(Map.Entry::getValue)
                .findFirst();
    }

    /** A copy with one more header (replacing one of the same name, whatever its case). */
    public Request withHeader(String name, String value) {
        Map<String, String> copy = new LinkedHashMap<>();
        headers.forEach((key, old) -> {
            if (!key.equalsIgnoreCase(name)) {
                copy.put(key, old);
            }
        });
        copy.put(name, value);
        return new Request(method, uri, copy, body);
    }
}
