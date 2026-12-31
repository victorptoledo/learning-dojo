package dojo;

import java.util.List;
import java.util.Map;

public record Rule(String name, Effect effect, List<String> users, List<String> actions, List<String> resources, Map<String, String> facts) {
    public enum Effect {
        ALLOW,
        DENY
    }
}
