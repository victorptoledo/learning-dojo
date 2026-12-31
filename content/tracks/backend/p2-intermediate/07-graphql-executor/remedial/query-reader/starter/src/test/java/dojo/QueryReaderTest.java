package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class QueryReaderTest {
    @Test
    void a_user_with_a_name() {
        var name = new Field("name", "name", Map.of(), List.of());
        assertEquals(List.of(new Field("me", "user", Map.of("id", 5L), List.of(name))), QueryReader.read("{ me: user(id: 5) { name } }"));
    }
}
