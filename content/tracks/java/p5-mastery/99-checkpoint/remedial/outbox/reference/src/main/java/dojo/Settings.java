package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/** The settings of the service. */
public record Settings(int port, String style, String token) {
    /** Reads and checks every setting. */
    public static Settings fromEnv(Map<String, String> env) {
        List<String> problems = new ArrayList<>();
        int port = port(value(env, "PORT", "8080"), problems);
        String style = value(env, "STYLE", "plain");
        try {
            Styles.named(style);
        } catch (IllegalArgumentException e) {
            problems.add("STYLE: " + e.getMessage());
        }
        String token = value(env, "TOKEN", "");
        if (token.isEmpty()) {
            problems.add("TOKEN: missing");
        }
        if (!problems.isEmpty()) {
            throw new SettingsException(problems);
        }
        return new Settings(port, style, token);
    }

    private static String value(Map<String, String> env, String key, String missing) {
        String value = env.get(key);
        return value == null || value.isBlank() ? missing : value.strip();
    }

    private static int port(String text, List<String> problems) {
        try {
            int port = Integer.parseInt(text);
            if (port >= 1 && port <= 65535) {
                return port;
            }
        } catch (NumberFormatException e) {
            // reported below, like a number out of range
        }
        problems.add("PORT: '" + text + "' is not a port");
        return 0;
    }

    @Override
    public String toString() {
        return "Settings[port=" + port + ", style=" + style + ", token=***]";
    }
}
