package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class ExamplesGradingTest {
    /** A map that keeps its order. */
    static Map<String, Object> o(Object... members) {
        Map<String, Object> map = new LinkedHashMap<>();
        for (int i = 0; i < members.length; i += 2) {
            map.put((String) members[i], members[i + 1]);
        }
        return map;
    }

    static void check(Map<String, Object> schema, Object example, String... expected) {
        assertEquals(List.of(expected), Examples.check(schema, example).stream().map(f -> (f.path() + " " + f.text()).strip()).toList());
    }

    @Test
    void every_type_fits_only_itself() {
        Map<String, Object> values = o("object", o(), "array", List.of(), "string", "x", "integer", 1, "boolean", true, "null", null);
        values.forEach((type, right) -> values.forEach((other, value) -> {
            if (type.equals(other)) {
                check(o("type", type), value);
            } else {
                check(o("type", type), value, "expected " + type + " but got " + other);
            }
        }));
    }

    @Test
    void two_kinds_of_numbers() {
        check(o("type", "number"), 2);
        check(o("type", "number"), 2.5);
        check(o("type", "integer"), 2.0);
        check(o("type", "integer"), 2.5, "expected integer but got number");
        check(o("type", "string"), 2.0, "expected string but got integer");
    }

    @Test
    void limits_of_values() {
        var size = o("type", "integer", "minimum", 5, "maximum", 8);
        check(size, 5);
        check(size, 8);
        check(size, 3, "3 is less than 5");
        check(size, 9, "9 is more than 8");
        check(size, "nine", "expected integer but got string");
        check(o("maxLength", 3), "abc");
        check(o("maxLength", 3), "abcd", "is longer than 3");
        check(o("minimum", 5, "maxLength", 3), true);
        var colour = o("enum", Arrays.asList("green", null));
        check(colour, "green");
        check(colour, null);
        check(colour, "red", "\"red\" is not one of the allowed values");
        check(colour, 7, "7 is not one of the allowed values");
        check(o("enum", List.of("a"), "maxLength", 1), "bb", "\"bb\" is not one of the allowed values", "is longer than 1");
    }

    @Test
    void members_that_are_missing_or_too_many() {
        var schema = o("required", List.of("name", "id"), "properties", o("id", o("type", "integer"), "a/b~c", o("type", "string")),
                "additionalProperties", false);
        check(schema, o("name", null, "id", 1), "/name is not in the schema");
        check(schema, o("z", 1, "a/b~c", 1, "b", 2),
                "/name is missing", "/id is missing", "/a~1b~0c expected string but got integer", "/z is not in the schema", "/b is not in the schema");
        check(o("properties", o("id", o("type", "integer"))), o("more", 1));
    }

    @Test
    void deep_inside() {
        var pet = o("type", "object", "required", List.of("name"), "properties", o("name", o("type", "string", "maxLength", 5)));
        var schema = o("type", "object", "properties", o("pets", o("type", "array", "items", pet)));
        check(schema, o("pets", List.of(o("name", "Rex"))));
        check(schema, o("pets", List.of(o("name", "Rex"), o(), "Tom", o("name", "Bartholomew"))),
                "/pets/1/name is missing", "/pets/2 expected object but got string", "/pets/3/name is longer than 5");
        check(schema, o("pets", null), "/pets expected array but got null");
    }
}
