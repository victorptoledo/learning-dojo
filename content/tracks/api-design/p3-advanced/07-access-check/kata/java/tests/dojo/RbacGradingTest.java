package dojo;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class RbacGradingTest {
    final Rbac rbac = new Rbac(
            Map.of("viewer", Set.of("documents:read"),
                    "editor", Set.of("documents:write"),
                    "admin", Set.of("users:manage", "documents:*"),
                    "auditor", Set.of("audit:read")),
            Map.of("editor", Set.of("viewer"), "admin", Set.of("editor")));

    @Test
    void roles_inherit_transitively() {
        assertTrue(rbac.allows(Set.of("editor"), "documents:read"));
        assertTrue(rbac.allows(Set.of("admin"), "documents:read"));
        assertFalse(rbac.allows(Set.of("viewer"), "documents:write"));
    }

    @Test
    void a_wildcard_grants_every_action_on_its_type_only() {
        assertTrue(rbac.allows(Set.of("admin"), "documents:delete"));
        assertFalse(rbac.allows(Set.of("admin"), "audit:read"));
        assertFalse(rbac.allows(Set.of("admin"), "documentsx:read"));
    }

    @Test
    void any_of_several_roles_is_enough_and_unknown_roles_grant_nothing() {
        assertTrue(rbac.allows(Set.of("viewer", "auditor"), "audit:read"));
        assertFalse(rbac.allows(Set.of("intern"), "documents:read"));
        assertFalse(rbac.allows(Set.of(), "documents:read"));
    }

    @Test
    void an_inheritance_cycle_is_refused() {
        assertThrows(IllegalArgumentException.class, () -> new Rbac(
                Map.of("a", Set.of("x:read")), Map.of("a", Set.of("b"), "b", Set.of("c"), "c", Set.of("a"))));
    }
}
