package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** A parsed signature header: {@code t=<seconds>,v1=<hex>[,v1=<hex>...]}. */
public record SignatureHeader(long timestamp, List<String> signatures) {
    private static final Pattern ELEMENT = Pattern.compile("\\s*(?<key>[a-z][a-z0-9]*)=(?<value>[^\\s,=]+)\\s*");
    private static final Pattern SECONDS = Pattern.compile("\\d{1,12}");
    private static final Pattern HEX_256 = Pattern.compile("[0-9a-f]{64}");

    public SignatureHeader {
        signatures = List.copyOf(signatures);
    }

    public static SignatureHeader parse(String header) {
        if (header == null) {
            throw new IllegalArgumentException("no signature header");
        }
        Long timestamp = null;
        List<String> signatures = new ArrayList<>();
        for (String element : header.split(",", -1)) {
            Matcher m = ELEMENT.matcher(element);
            if (!m.matches()) {
                throw new IllegalArgumentException("malformed element: '" + element + "'");
            }
            String value = m.group("value");
            switch (m.group("key")) {
                case "t" -> {
                    if (timestamp != null || !SECONDS.matcher(value).matches()) {
                        throw new IllegalArgumentException("bad or repeated timestamp: " + value);
                    }
                    timestamp = Long.parseLong(value);
                }
                case "v1" -> {
                    if (!HEX_256.matcher(value).matches()) {
                        throw new IllegalArgumentException("v1 is not 64 lowercase hex digits");
                    }
                    signatures.add(value);
                }
                default -> {
                    // other schemes (v0, future ones) are ignored
                }
            }
        }
        if (timestamp == null || signatures.isEmpty()) {
            throw new IllegalArgumentException("a header needs t and at least one v1");
        }
        return new SignatureHeader(Objects.requireNonNull(timestamp), signatures);
    }
}
