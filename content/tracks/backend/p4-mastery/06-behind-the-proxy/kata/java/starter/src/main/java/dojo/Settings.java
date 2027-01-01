package dojo;

import java.time.Duration;
import java.util.List;
import java.util.Map;

/** The service's configuration, read once from the environment, twelve-factor style. */
public record Settings(int port, String databaseUrl, String logLevel, List<Cidr> trustedProxies, Duration shutdownGrace) {
    public Settings {
        trustedProxies = List.copyOf(trustedProxies);
    }

    /** The settings, or a ConfigException with every problem; see the README for the rules. */
    public static Settings fromEnv(Map<String, String> env) {
        throw new UnsupportedOperationException("todo: read the environment");
    }

    /** The settings with the database password replaced by ***, safe to log. */
    @Override
    public String toString() {
        throw new UnsupportedOperationException("todo: a redacted description");
    }
}
