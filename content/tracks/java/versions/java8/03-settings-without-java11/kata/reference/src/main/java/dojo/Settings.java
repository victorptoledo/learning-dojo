package dojo;

import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Collectors;

/** Settings of a Java 8 service: compiled with --release 8. */
public final class Settings {
    private Settings() {}

    public static Map<String, String> parse(String text) {
        Map<String, String> settings = new LinkedHashMap<>();
        String[] lines = text.split("\\r?\\n", -1);
        for (int i = 0; i < lines.length; i++) {
            String line = lines[i].trim();
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            int equals = line.indexOf('=');
            if (equals < 0) {
                throw new IllegalArgumentException("line " + (i + 1) + ": expected key = value");
            }
            String key = line.substring(0, equals).trim();
            if (key.isEmpty()) {
                throw new IllegalArgumentException("line " + (i + 1) + ": empty key");
            }
            settings.put(key, line.substring(equals + 1).trim());
        }
        return Collections.unmodifiableMap(settings);
    }

    public static Optional<String> get(Map<String, String> settings, String key) {
        return Optional.ofNullable(settings.get(key));
    }

    public static int intValue(Map<String, String> settings, String key, int defaultValue) {
        Optional<String> value = get(settings, key);
        if (!value.isPresent()) {
            return defaultValue;
        }
        try {
            return Integer.parseInt(value.get());
        } catch (NumberFormatException e) {
            return defaultValue;
        }
    }

    public static List<String> keysWithPrefix(Map<String, String> settings, String prefix) {
        return settings.keySet().stream()
                .filter(key -> key.startsWith(prefix))
                .sorted()
                .collect(Collectors.collectingAndThen(Collectors.toList(), Collections::unmodifiableList));
    }

    public static String banner(String title, int width) {
        String middle = " " + title + " ";
        if (width < middle.length() + 2) {
            throw new IllegalArgumentException("width " + width + " is too narrow for " + title);
        }
        int left = (width - middle.length()) / 2;
        int right = width - middle.length() - left;
        return equalsSigns(left) + middle + equalsSigns(right);
    }

    private static String equalsSigns(int count) {
        StringBuilder builder = new StringBuilder(count);
        for (int i = 0; i < count; i++) {
            builder.append('=');
        }
        return builder.toString();
    }
}
