package dojo;

import java.util.List;
import java.util.Map;
import java.util.Optional;

/** Settings of a Java 8 service: compiled with --release 8. */
public final class Settings {
    private Settings() {}

    public static Map<String, String> parse(String text) {
        throw new UnsupportedOperationException("todo: write parse");
    }

    public static Optional<String> get(Map<String, String> settings, String key) {
        throw new UnsupportedOperationException("todo: write get");
    }

    public static int intValue(Map<String, String> settings, String key, int defaultValue) {
        throw new UnsupportedOperationException("todo: write intValue");
    }

    public static List<String> keysWithPrefix(Map<String, String> settings, String prefix) {
        throw new UnsupportedOperationException("todo: write keysWithPrefix");
    }

    public static String banner(String title, int width) {
        throw new UnsupportedOperationException("todo: write banner");
    }
}
