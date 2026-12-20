package dojo;

import java.util.List;

/** A parsed signature header: {@code t=<seconds>,v1=<hex>[,v1=<hex>...]}. */
public record SignatureHeader(long timestamp, List<String> signatures) {
    public static SignatureHeader parse(String header) {
        // Yours: parse it with java.util.regex, as README.md describes.
        throw new IllegalArgumentException("not implemented");
    }
}
