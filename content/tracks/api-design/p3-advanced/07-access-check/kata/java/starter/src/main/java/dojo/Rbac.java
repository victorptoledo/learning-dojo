package dojo;

import java.util.Map;
import java.util.Set;

public final class Rbac {
    private final Map<String, Set<String>> permissions;

    public Rbac(Map<String, Set<String>> permissionsByRole, Map<String, Set<String>> inherits) {
        this.permissions = permissionsByRole;
    }

    public boolean allows(Set<String> roles, String permission) {
        return roles.stream().anyMatch(role -> permissions.getOrDefault(role, Set.of()).contains(permission));
    }
}
