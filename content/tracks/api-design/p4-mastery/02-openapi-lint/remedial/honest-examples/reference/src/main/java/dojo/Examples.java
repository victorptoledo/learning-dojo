package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/** Checks an example against its schema. */
public class Examples {
    public static List<Finding> check(Map<String, Object> schema, Object example) {
        List<Finding> findings = new ArrayList<>();
        check(findings, "", schema, example);
        return findings;
    }

    private static void check(List<Finding> findings, String path, Map<?, ?> schema, Object value) {
        String type = typeOf(value);
        Object wanted = schema.get("type");
        if (wanted != null && !wanted.equals(type) && !(wanted.equals("number") && type.equals("integer"))) {
            findings.add(new Finding(path, "expected " + wanted + " but got " + type));
            return;
        }
        if (schema.get("enum") instanceof List<?> allowed && !allowed.contains(value)) {
            findings.add(new Finding(path, show(value) + " is not one of the allowed values"));
        }
        if (value instanceof Number number) {
            if (schema.get("minimum") instanceof Number least && number.doubleValue() < least.doubleValue()) {
                findings.add(new Finding(path, value + " is less than " + least));
            }
            if (schema.get("maximum") instanceof Number most && number.doubleValue() > most.doubleValue()) {
                findings.add(new Finding(path, value + " is more than " + most));
            }
        }
        if (value instanceof String text && schema.get("maxLength") instanceof Integer most && text.length() > most) {
            findings.add(new Finding(path, "is longer than " + most));
        }
        if (value instanceof Map<?, ?> members) {
            object(findings, path, schema, members);
        }
        if (value instanceof List<?> list && schema.get("items") instanceof Map<?, ?> items) {
            for (int i = 0; i < list.size(); i++) {
                check(findings, path + "/" + i, items, list.get(i));
            }
        }
    }

    private static void object(List<Finding> findings, String path, Map<?, ?> schema, Map<?, ?> members) {
        if (schema.get("required") instanceof List<?> required) {
            required.stream().filter(name -> !members.containsKey(name)).forEach(name -> findings.add(new Finding(path + step(name), "is missing")));
        }
        Map<?, ?> properties = schema.get("properties") instanceof Map<?, ?> map ? map : Map.of();
        properties.forEach((name, inner) -> {
            if (members.containsKey(name)) {
                check(findings, path + step(name), (Map<?, ?>) inner, members.get(name));
            }
        });
        if (Boolean.FALSE.equals(schema.get("additionalProperties"))) {
            members.keySet().stream().filter(name -> !properties.containsKey(name))
                    .forEach(name -> findings.add(new Finding(path + step(name), "is not in the schema")));
        }
    }

    private static String step(Object name) {
        return "/" + name.toString().replace("~", "~0").replace("/", "~1");
    }

    private static String show(Object value) {
        return value instanceof String ? "\"" + value + "\"" : String.valueOf(value);
    }

    private static String typeOf(Object value) {
        return switch (value) {
            case null -> "null";
            case Map<?, ?> map -> "object";
            case List<?> list -> "array";
            case String text -> "string";
            case Boolean bool -> "boolean";
            case Number number -> number.doubleValue() == Math.rint(number.doubleValue()) ? "integer" : "number";
            default -> value.getClass().getSimpleName();
        };
    }
}
