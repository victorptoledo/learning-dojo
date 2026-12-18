package dojo.guard;

import java.util.HashMap;
import java.util.Map;

/** A strangler fig facade: routes each request to the legacy or the new system, path by path. See README.md. */
public final class Strangler {

    private final Map<String, Integer> rollout = new HashMap<>();

    public void setRollout(String prefix, int percent) {
        if (!prefix.startsWith("/") || percent < 0 || percent > 100) {
            throw new IllegalArgumentException("bad rollout " + prefix + " " + percent);
        }
        rollout.put(prefix, percent);
    }

    public static int bucket(String userId) {
        return Math.floorMod(userId.hashCode(), 100);
    }

    public String route(String path, String userId) {
        String best = null;
        for (String prefix : rollout.keySet()) {
            boolean covers = path.equals(prefix) || path.startsWith(prefix.endsWith("/") ? prefix : prefix + "/");
            if (covers && (best == null || prefix.length() > best.length())) {
                best = prefix;
            }
        }
        if (best == null) {
            return "legacy";
        }
        return bucket(userId) < rollout.get(best) ? "new" : "legacy";
    }
}
