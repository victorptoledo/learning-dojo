package dojo;

import java.util.Map;

/** The settings of the service. todo: toString must not show the token. */
public record Settings(int port, String style, String token) {
    /** Reads and checks every setting. */
    public static Settings fromEnv(Map<String, String> env) {
        throw new UnsupportedOperationException("todo fromEnv with " + env.keySet());
    }
}
