package dojo;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

/** Roles grant permissions; a role also has every permission of the roles it inherits. */
public final class Rbac {
    private final Map<String, Set<String>> effective = new HashMap<>();

    public Rbac(Map<String, Set<String>> permissionsByRole, Map<String, Set<String>> inherits) {
        Set<String> roles = new HashSet<>(permissionsByRole.keySet());
        roles.addAll(inherits.keySet());
        inherits.values().forEach(roles::addAll);
        for (String role : roles) {
            effective.put(role, Set.copyOf(resolve(role, permissionsByRole, inherits, new HashSet<>(), new ArrayDeque<>())));
        }
    }

    private static Set<String> resolve(String role, Map<String, Set<String>> permissions, Map<String, Set<String>> inherits,
                                       Set<String> done, Deque<String> path) {
        if (path.contains(role)) {
            throw new IllegalArgumentException("role inheritance cycle through " + role);
        }
        path.push(role);
        Set<String> result = new HashSet<>(permissions.getOrDefault(role, Set.of()));
        for (String parent : inherits.getOrDefault(role, Set.of())) {
            result.addAll(resolve(parent, permissions, inherits, done, path));
        }
        path.pop();
        return result;
    }

    public boolean allows(Set<String> roles, String permission) {
        String type = permission.contains(":") ? permission.substring(0, permission.indexOf(':')) : null;
        for (String role : roles) {
            Set<String> granted = effective.getOrDefault(role, Set.of());
            if (granted.contains(permission) || (type != null && granted.contains(type + ":*"))) {
                return true;
            }
        }
        return false;
    }
}
