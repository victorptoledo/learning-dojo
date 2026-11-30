package dojo.apiclient;

import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;

/** An HTTP response. Header names are kept as given; {@link #header} looks them up ignoring case. */
public record Response(int status, Map<String, String> headers, String body) {

    public Response {
        headers = Map.copyOf(headers);
    }

    public Optional<String> header(String name) {
        return headers.entrySet().stream()
                .filter(e -> e.getKey().toLowerCase(Locale.ROOT).equals(name.toLowerCase(Locale.ROOT)))
                .map(Map.Entry::getValue)
                .findFirst();
    }

    /** A copy with one more header (replacing one of the same name, whatever its case). */
    public Response withHeader(String name, String value) {
        Map<String, String> copy = new LinkedHashMap<>();
        headers.forEach((key, old) -> {
            if (!key.equalsIgnoreCase(name)) {
                copy.put(key, old);
            }
        });
        copy.put(name, value);
        return new Response(status, copy, body);
    }
}
