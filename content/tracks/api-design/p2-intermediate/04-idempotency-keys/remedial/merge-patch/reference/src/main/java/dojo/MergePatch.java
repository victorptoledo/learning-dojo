package dojo;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Objects;

/** JSON Merge Patch, RFC 7396. */
public class MergePatch {
    public static Object apply(Object target, Object patch) {
        if (!(patch instanceof Map<?, ?> changes)) {
            return patch;
        }
        Map<Object, Object> result = new LinkedHashMap<>();
        if (target instanceof Map<?, ?> members) {
            result.putAll(members);
        }
        changes.forEach((name, change) -> {
            if (change == null) {
                result.remove(name);
            } else {
                result.put(name, apply(result.get(name), change));
            }
        });
        return result;
    }

    /** The smallest patch that makes "to" out of "from". */
    public static Object diff(Object from, Object to) {
        if (!(from instanceof Map<?, ?> before && to instanceof Map<?, ?> after)) {
            return to;
        }
        Map<Object, Object> patch = new LinkedHashMap<>();
        before.keySet().stream().filter(name -> !after.containsKey(name)).forEach(name -> patch.put(name, null));
        after.forEach((name, value) -> {
            if (!Objects.equals(before.get(name), value)) {
                patch.put(name, diff(before.get(name), value));
            }
        });
        return patch;
    }

    /** Can a patch make this at all? */
    public static boolean canDiff(Object to) {
        return !(to instanceof Map<?, ?> members) || members.values().stream().allMatch(value -> value != null && canDiff(value));
    }
}
