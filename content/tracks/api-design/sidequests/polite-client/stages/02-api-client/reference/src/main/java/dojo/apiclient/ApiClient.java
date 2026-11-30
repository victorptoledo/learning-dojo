package dojo.apiclient;

import java.time.Instant;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.Supplier;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** The client an application uses: JSON headers, idempotency keys and deprecation warnings. See README.md. */
public final class ApiClient {

    public static final String USER_AGENT = "dojo-client/1.0";

    private static final Pattern DEPRECATION_LINK = Pattern.compile("<([^>]*)>\\s*;[^,]*rel=\"?deprecation\"?");

    private final Transport transport;
    private final String baseUrl;
    private final Supplier<String> keys;
    private final Map<String, String> warnings = new LinkedHashMap<>();

    public ApiClient(Transport transport, String baseUrl, Supplier<String> keys) {
        this.transport = transport;
        this.baseUrl = baseUrl.endsWith("/") ? baseUrl.substring(0, baseUrl.length() - 1) : baseUrl;
        this.keys = keys;
    }

    public Response get(String path) {
        return send(new Request("GET", baseUrl + path, headers(), ""), path);
    }

    public Response post(String path, String json) {
        Map<String, String> headers = headers();
        headers.put("Content-Type", "application/json");
        headers.put("Idempotency-Key", keys.get());
        return send(new Request("POST", baseUrl + path, headers, json), path);
    }

    public List<String> deprecations() {
        return List.copyOf(new ArrayList<>(warnings.values()));
    }

    private static Map<String, String> headers() {
        Map<String, String> headers = new LinkedHashMap<>();
        headers.put("Accept", "application/json");
        headers.put("User-Agent", USER_AGENT);
        return headers;
    }

    private Response send(Request request, String path) {
        Response response = transport.send(request);
        String endpoint = request.method() + " " + path;
        if (!warnings.containsKey(endpoint)) {
            warning(endpoint, response).ifPresent(text -> warnings.put(endpoint, text));
        }
        return response;
    }

    private static Optional<String> warning(String endpoint, Response response) {
        Optional<String> deprecation = response.header("Deprecation").map(String::strip);
        Optional<LocalDate> sunset = response.header("Sunset").flatMap(ApiClient::httpDate);
        if (deprecation.isEmpty() && sunset.isEmpty()) {
            return Optional.empty();
        }
        StringBuilder text = new StringBuilder(endpoint);
        if (deprecation.isPresent()) {
            text.append(" is deprecated");
            String value = deprecation.get();
            if (value.matches("@-?\\d+")) {
                LocalDate since = Instant.ofEpochSecond(Long.parseLong(value.substring(1))).atZone(ZoneOffset.UTC).toLocalDate();
                text.append(" since ").append(since);
            }
            sunset.ifPresent(date -> text.append(", sunset ").append(date));
        } else {
            text.append(" ends on ").append(sunset.get());
        }
        response.header("Link").ifPresent(link -> {
            Matcher matcher = DEPRECATION_LINK.matcher(link);
            if (matcher.find()) {
                text.append("; see ").append(matcher.group(1));
            }
        });
        return Optional.of(text.toString());
    }

    private static Optional<LocalDate> httpDate(String value) {
        try {
            return Optional.of(ZonedDateTime.parse(value.strip(), DateTimeFormatter.RFC_1123_DATE_TIME)
                    .withZoneSameInstant(ZoneOffset.UTC).toLocalDate());
        } catch (DateTimeParseException unreadable) {
            return Optional.empty();
        }
    }
}
