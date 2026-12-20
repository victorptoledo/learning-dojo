package dojo.library;

import java.util.ArrayList;
import java.util.Collection;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * A fake database, given. Tables hold rows of text columns, the way a driver hands them over, and
 * every select is one query: it is counted and logged.
 */
public final class Database {

    private final Map<String, List<Map<String, String>>> tables = new LinkedHashMap<>();
    public final List<String> log = new ArrayList<>();
    public int queries;

    public void insert(String table, Map<String, String> row) {
        tables.computeIfAbsent(table, t -> new ArrayList<>()).add(Map.copyOf(row));
    }

    /** SELECT * FROM table WHERE column IN (values), rows in the order they were inserted. */
    public List<Map<String, String>> select(String table, String column, Collection<String> values) {
        if (values.isEmpty()) {
            throw new IllegalArgumentException("an empty IN list is a syntax error");
        }
        queries++;
        log.add("SELECT " + table + " WHERE " + column + " IN (" + String.join(", ", values) + ")");
        return tables.getOrDefault(table, List.of()).stream()
                .filter(row -> values.contains(row.get(column)))
                .toList();
    }
}
