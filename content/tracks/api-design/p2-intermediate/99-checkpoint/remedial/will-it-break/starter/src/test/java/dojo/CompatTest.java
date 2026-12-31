package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class CompatTest {
    @Test
    void a_field_is_gone() {
        Field city = new Field("string", true, Set.of());
        assertEquals(List.of("response.city: removed"), Compat.breaking(new Shape(Map.of(), Map.of("city", city)), new Shape(Map.of(), Map.of())));
    }
}
