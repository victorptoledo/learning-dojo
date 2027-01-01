package dojo;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** The service's configuration, read once from the environment, twelve-factor style. */
public record Settings(int port, String databaseUrl, String logLevel, List<Cidr> trustedProxies, Duration shutdownGrace) {
    private static final List<String> LEVELS = List.of("DEBUG", "INFO", "WARN", "ERROR");
    private static final Set<String> SCHEMES = Set.of("postgres://", "postgresql://");

    public Settings {
        trustedProxies = List.copyOf(trustedProxies);
    }

    public static Settings fromEnv(Map<String, String> env) {
        var problems = new ArrayList<String>();

        int port = number(env, "PORT", 8080, 1, 65535, problems);

        var databaseUrl = value(env, "DATABASE_URL");
        if (databaseUrl == null) {
            problems.add("DATABASE_URL is required");
        } else if (SCHEMES.stream().noneMatch(databaseUrl::startsWith)) {
            problems.add("DATABASE_URL must be a postgres:// or postgresql:// URL");
        }

        var level = value(env, "LOG_LEVEL");
        var logLevel = level == null ? "INFO" : level.toUpperCase();
        if (!LEVELS.contains(logLevel)) {
            problems.add("LOG_LEVEL must be one of DEBUG, INFO, WARN, ERROR, got \"" + level + "\"");
        }

        var proxies = new ArrayList<Cidr>();
        var list = value(env, "TRUSTED_PROXIES");
        if (list != null) {
            for (var entry : list.split(",")) {
                if (entry.isBlank()) {
                    continue;
                }
                try {
                    proxies.add(Cidr.parse(entry.trim()));
                } catch (IllegalArgumentException e) {
                    problems.add("TRUSTED_PROXIES has an invalid entry \"" + entry.trim() + "\"");
                }
            }
        }

        int grace = number(env, "SHUTDOWN_GRACE_SECONDS", 20, 0, 300, problems);

        if (!problems.isEmpty()) {
            throw new ConfigException(problems);
        }
        return new Settings(port, databaseUrl, logLevel, proxies, Duration.ofSeconds(grace));
    }

    private static String value(Map<String, String> env, String name) {
        var value = env.get(name);
        return value == null || value.isBlank() ? null : value.trim();
    }

    private static int number(Map<String, String> env, String name, int fallback, int min, int max, List<String> problems) {
        var text = value(env, name);
        if (text == null) {
            return fallback;
        }
        try {
            int number = Integer.parseInt(text);
            if (number >= min && number <= max) {
                return number;
            }
        } catch (NumberFormatException e) {
            // reported below
        }
        problems.add(name + " must be a number from " + min + " to " + max + ", got \"" + text + "\"");
        return fallback;
    }

    /** The settings with the database password replaced by ***, safe to log. */
    @Override
    public String toString() {
        return "Settings[port=" + port + ", databaseUrl=" + redact(databaseUrl) + ", logLevel=" + logLevel
                + ", trustedProxies=" + trustedProxies.size() + ", shutdownGrace=" + shutdownGrace + "]";
    }

    static String redact(String url) {
        int scheme = url.indexOf("://");
        int at = url.indexOf('@', scheme + 3);
        if (scheme < 0 || at < 0) {
            return url;
        }
        int colon = url.indexOf(':', scheme + 3);
        if (colon < 0 || colon > at) {
            return url;
        }
        return url.substring(0, colon + 1) + "***" + url.substring(at);
    }
}
