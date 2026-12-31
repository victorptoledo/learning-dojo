package dojo;

import java.util.List;
import java.util.Map;
import java.util.Set;

/** Checks that every module uses only its own tables. */
public class TableRules {
    public TableRules(Map<String, Set<String>> owners) {
        // todo
    }

    public static Set<String> tables(String sql) {
        throw new UnsupportedOperationException("todo tables");
    }

    public List<String> violations(List<Query> queries) {
        throw new UnsupportedOperationException("todo violations");
    }
}
