package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class PoliciesTest {
    @Test
    void what_nobody_allowed_is_forbidden() {
        var rule = new Rule("readers", Rule.Effect.ALLOW, List.of("*"), List.of("photos:read"), List.of("*"), Map.of());
        var policies = new Policies(List.of(rule));
        assertEquals(new Decision(true, "readers"), policies.check(new Request("ada", "photos:read", "photo/1", Map.of())));
        assertEquals(new Decision(false, "no rule"), policies.check(new Request("ada", "photos:delete", "photo/1", Map.of())));
    }
}
