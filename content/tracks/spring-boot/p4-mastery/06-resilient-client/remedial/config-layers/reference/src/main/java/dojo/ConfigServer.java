package dojo;

import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.regex.MatchResult;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Combines the configuration files of a service, as Spring Cloud Config does. */
public class ConfigServer {
    private static final Pattern PLACEHOLDER = Pattern.compile("\\$\\{([^:}]+)(?::([^}]*))?}");

    private final Map<String, Map<String, String>> files;

    public ConfigServer(Map<String, Map<String, String>> files) {
        this.files = files;
    }

    public Map<String, String> settings(String application, String profile) {
        List<String> names = profile == null
                ? List.of("application", application)
                : List.of("application", application, "application-" + profile, application + "-" + profile);
        Map<String, String> combined = new TreeMap<>();
        for (String name : names) {
            combined.putAll(files.getOrDefault(name, Map.of()));
        }
        Map<String, String> result = new TreeMap<>();
        combined.forEach((key, value) -> result.put(key, fill(key, combined, new HashSet<>())));
        return result;
    }

    /** The value of a key without placeholders. {@code open} has the keys that are being filled in. */
    private static String fill(String key, Map<String, String> settings, Set<String> open) {
        if (!open.add(key)) {
            throw new IllegalStateException("circle at " + key);
        }
        String value = PLACEHOLDER.matcher(settings.get(key))
                .replaceAll(match -> Matcher.quoteReplacement(lookUp(match, settings, open)));
        open.remove(key);
        return value;
    }

    private static String lookUp(MatchResult match, Map<String, String> settings, Set<String> open) {
        String wanted = match.group(1);
        if (settings.containsKey(wanted)) {
            return fill(wanted, settings, open);
        }
        if (match.group(2) == null) {
            throw new IllegalArgumentException("no value for " + wanted);
        }
        return match.group(2);
    }
}
