package dojo;

import java.util.Map;

/** Combines the configuration files of a service, as Spring Cloud Config does. */
public class ConfigServer {
    public ConfigServer(Map<String, Map<String, String>> files) {
        // todo
    }

    public Map<String, String> settings(String application, String profile) {
        throw new UnsupportedOperationException("todo settings");
    }
}
