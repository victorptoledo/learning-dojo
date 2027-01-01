package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class AccessTest {
    @Test
    void an_editor_can_read() {
        Rbac rbac = new Rbac(Map.of("viewer", Set.of("documents:read"), "editor", Set.of("documents:write")),
                Map.of("editor", Set.of("viewer")));
        assertTrue(rbac.allows(Set.of("editor"), "documents:read"));
    }

    @Test
    void an_email_is_masked_without_the_scope() {
        Map<String, Object> out = PiiRedactor.redact(Map.of("email", "ana@example.com"), Map.of("email", PiiKind.EMAIL), Set.of());
        assertEquals("a***@example.com", out.get("email"));
    }
}
