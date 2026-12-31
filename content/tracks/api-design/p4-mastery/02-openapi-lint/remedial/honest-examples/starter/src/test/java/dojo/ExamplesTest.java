package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ExamplesTest {
    @Test
    void a_price_that_is_a_text() {
        Map<String, Object> schema = Map.of("type", "object", "properties", Map.of("price", Map.of("type", "integer")));
        assertEquals(List.of(), Examples.check(schema, Map.of("price", 5)));
        assertEquals(List.of(new Finding("/price", "expected integer but got string")), Examples.check(schema, Map.of("price", "5")));
    }
}
