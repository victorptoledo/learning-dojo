package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.List;
import java.util.Map;
import java.util.Set;
import org.junit.jupiter.api.Test;

class CompatGradingTest {
    /** "string!" is required, "string" is optional, "string!A,B" has values. */
    static Map<String, Field> fields(String... pairs) {
        Map<String, Field> fields = new java.util.HashMap<>();
        for (int i = 0; i < pairs.length; i += 2) {
            String[] parts = pairs[i + 1].split("[!?]", 2);
            Set<String> values = parts.length < 2 || parts[1].isEmpty() ? Set.of() : Set.of(parts[1].split(","));
            fields.put(pairs[i], new Field(parts[0], pairs[i + 1].contains("!"), values));
        }
        return fields;
    }

    static void both(Map<String, Field> before, Map<String, Field> after, String... expected) {
        assertEquals(List.of(expected), Compat.breaking(new Shape(before, before), new Shape(after, after)));
    }

    @Test
    void fields_come_and_go() {
        both(fields("a", "int!"), fields("a", "int!", "b", "int"));
        both(fields("a", "int!"), fields("a", "int!", "b", "int!"), "request.b: new required field");
        both(fields("a", "int!", "b", "int"), fields("a", "int!"), "request.b: removed", "response.b: removed");
    }

    @Test
    void required_and_optional() {
        both(fields("a", "int"), fields("a", "int!"), "request.a: became required");
        both(fields("a", "int!"), fields("a", "int"), "response.a: became optional");
    }

    @Test
    void another_type_says_it_all() {
        both(fields("a", "string!X,Y"), fields("a", "int"), "request.a: type string became int", "response.a: type string became int");
    }

    @Test
    void enums() {
        both(fields("a", "string!X,Y"), fields("a", "string!Y,Z,B"), "request.a: no longer accepts X", "response.a: can now be B, Z");
        both(fields("a", "string!Q,P,X"), fields("a", "string!X"), "request.a: no longer accepts P, Q");
        both(fields("a", "string!X"), fields("a", "string!X"));
    }

    @Test
    void enums_and_every_value() {
        both(fields("a", "string!"), fields("a", "string!X"), "request.a: no longer accepts every value");
        both(fields("a", "string!X"), fields("a", "string!"), "response.a: can now be every value");
        both(fields("a", "string!"), fields("a", "string!"));
    }

    @Test
    void the_order_of_a_long_list() {
        var before = new Shape(fields("z", "int", "b", "string?A,B"), fields("z", "int!", "b", "string!A"));
        var after = new Shape(fields("z", "text", "b", "string!A", "a", "int!"), fields("b", "string?A,C"));
        assertEquals(List.of("request.a: new required field", "request.b: became required", "request.b: no longer accepts B",
                "request.z: type int became text", "response.b: became optional", "response.b: can now be C", "response.z: removed"),
                Compat.breaking(before, after));
        assertTrue(Compat.needsMajor(before, after));
        assertFalse(Compat.needsMajor(before, before));
    }
}
