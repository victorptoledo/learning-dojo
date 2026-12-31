package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.HashMap;
import java.util.Map;
import org.junit.jupiter.api.Test;

class MergePatchTest {
    @Test
    void a_person_moves() {
        Map<String, Object> person = Map.of("name", "Ada", "city", "Lisbon", "phone", "123");
        Map<String, Object> patch = new HashMap<>(Map.of("city", "Porto"));
        patch.put("phone", null);
        Object once = MergePatch.apply(person, patch);
        assertEquals(Map.of("name", "Ada", "city", "Porto"), once);
        assertEquals(once, MergePatch.apply(once, patch));
    }
}
