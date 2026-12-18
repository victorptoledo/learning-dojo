package dojo.webhooks;

import java.util.Map;

/** Posts a delivery and returns the HTTP status; a network failure is an {@code UncheckedIOException}. */
@FunctionalInterface
public interface Sender {
    int post(String url, Map<String, String> headers, String body);
}
