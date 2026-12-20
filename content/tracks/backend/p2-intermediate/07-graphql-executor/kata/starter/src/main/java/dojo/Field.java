package dojo;

import java.util.List;
import java.util.Map;

/** One field of a parsed query: {@code alias: name(args) { selection }}. */
public record Field(String alias, String name, Map<String, Object> args, List<Field> selection) {
    public Field {
        args = Map.copyOf(args);
        selection = List.copyOf(selection);
    }

    public static Field of(String name, Field... selection) {
        return new Field(null, name, Map.of(), List.of(selection));
    }

    public static Field of(String name, Map<String, Object> args, Field... selection) {
        return new Field(null, name, args, List.of(selection));
    }

    /** The same field under another key in the response. */
    public Field as(String alias) {
        return new Field(alias, name, args, selection);
    }

    /** The key of this field in the response: its alias, or its name. */
    public String responseKey() {
        return alias != null ? alias : name;
    }
}
