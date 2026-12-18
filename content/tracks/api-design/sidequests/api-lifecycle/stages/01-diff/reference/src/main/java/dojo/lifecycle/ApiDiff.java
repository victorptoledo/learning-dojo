package dojo.lifecycle;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Compares two versions of an API description. See README.md. */
public final class ApiDiff {

    private ApiDiff() {}

    public static List<Change> diff(List<Operation> before, List<Operation> after) {
        Map<String, Operation> old = index(before);
        Map<String, Operation> now = index(after);
        List<Change> changes = new ArrayList<>();
        for (String key : old.keySet()) {
            if (!now.containsKey(key)) {
                changes.add(new Change("operation-removed", key, true));
            }
        }
        for (Operation operation : now.values()) {
            Operation previous = old.get(operation.key());
            if (previous == null) {
                changes.add(new Change("operation-added", operation.key(), false));
                continue;
            }
            params(operation.key(), previous.params(), operation.params(), changes);
            fields(operation.key(), previous.response(), operation.response(), changes);
        }
        changes.sort(Comparator.comparing(Change::where).thenComparing(Change::kind));
        return changes;
    }

    private static void params(String key, List<Field> before, List<Field> after, List<Change> changes) {
        Map<String, Field> old = byName(before);
        Map<String, Field> now = byName(after);
        for (Field field : old.values()) {
            String where = key + " param " + field.name();
            Field next = now.get(field.name());
            if (next == null) {
                changes.add(new Change("param-removed", where, false));
            } else {
                if (!next.type().equals(field.type())) {
                    changes.add(new Change("param-type-changed", where, true));
                }
                if (next.required() && !field.required()) {
                    changes.add(new Change("param-now-required", where, true));
                } else if (!next.required() && field.required()) {
                    changes.add(new Change("param-now-optional", where, false));
                }
            }
        }
        for (Field field : now.values()) {
            if (!old.containsKey(field.name())) {
                String where = key + " param " + field.name();
                changes.add(field.required()
                        ? new Change("param-added-required", where, true)
                        : new Change("param-added", where, false));
            }
        }
    }

    private static void fields(String key, List<Field> before, List<Field> after, List<Change> changes) {
        Map<String, Field> old = byName(before);
        Map<String, Field> now = byName(after);
        for (Field field : old.values()) {
            String where = key + " field " + field.name();
            Field next = now.get(field.name());
            if (next == null) {
                changes.add(new Change("field-removed", where, true));
            } else {
                if (!next.type().equals(field.type())) {
                    changes.add(new Change("field-type-changed", where, true));
                }
                if (!next.required() && field.required()) {
                    changes.add(new Change("field-now-optional", where, true));
                } else if (next.required() && !field.required()) {
                    changes.add(new Change("field-now-required", where, false));
                }
            }
        }
        for (Field field : now.values()) {
            if (!old.containsKey(field.name())) {
                changes.add(new Change("field-added", key + " field " + field.name(), false));
            }
        }
    }

    private static Map<String, Operation> index(List<Operation> operations) {
        Map<String, Operation> map = new LinkedHashMap<>();
        for (Operation operation : operations) {
            if (map.put(operation.key(), operation) != null) {
                throw new IllegalArgumentException("duplicate operation " + operation.key());
            }
        }
        return map;
    }

    private static Map<String, Field> byName(List<Field> fields) {
        Map<String, Field> map = new LinkedHashMap<>();
        for (Field field : fields) {
            map.put(field.name(), field);
        }
        return map;
    }
}
