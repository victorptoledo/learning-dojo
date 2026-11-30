package dojo.apiclient;

import java.net.URI;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Follows Link rel="next" headers page after page. See README.md. */
public final class Pages {

    private static final Pattern LINK = Pattern.compile("<([^>]*)>((?:\\s*;\\s*[^;,]+)*)");
    private static final Pattern REL = Pattern.compile("(?i)rel\\s*=\\s*(?:\"([^\"]*)\"|([^\\s;\"]+))");

    private Pages() {}

    public static Optional<String> next(String linkHeader, String base) {
        Matcher link = LINK.matcher(linkHeader);
        while (link.find()) {
            Matcher rel = REL.matcher(link.group(2));
            if (rel.find()) {
                String value = rel.group(1) != null ? rel.group(1) : rel.group(2);
                boolean isNext = Arrays.stream(value.trim().split("\\s+"))
                        .anyMatch(token -> token.equalsIgnoreCase("next"));
                if (isNext) {
                    return Optional.of(URI.create(base).resolve(link.group(1).trim()).toString());
                }
            }
        }
        return Optional.empty();
    }

    public static List<String> all(Transport transport, String firstUri, int maxPages) {
        if (maxPages < 1) {
            throw new IllegalArgumentException("maxPages must be at least 1");
        }
        List<String> bodies = new ArrayList<>();
        Set<String> seen = new HashSet<>();
        String uri = firstUri;
        while (uri != null && bodies.size() < maxPages) {
            if (!seen.add(uri)) {
                throw new IllegalStateException("pagination loop at " + uri);
            }
            Response response = transport.send(Request.get(uri));
            if (response.status() != 200) {
                throw new IllegalStateException("page " + (bodies.size() + 1) + " failed with " + response.status());
            }
            bodies.add(response.body());
            String current = uri;
            uri = response.header("Link").flatMap(header -> next(header, current)).orElse(null);
        }
        return List.copyOf(bodies);
    }
}
