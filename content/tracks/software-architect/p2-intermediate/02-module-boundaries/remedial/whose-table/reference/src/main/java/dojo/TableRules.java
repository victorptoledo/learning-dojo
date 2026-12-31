package dojo;

import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Checks that every module uses only its own tables. */
public class TableRules {
    private static final Pattern NOISE = Pattern.compile("'(?:[^']|'')*'|--[^\\n]*");
    private static final Pattern EXTRACT = Pattern.compile("\\bextract\\s*\\(\\s*\\w+\\s+from\\b");
    private static final String NAME = "(?:\\w+|\"[^\"]+\")";
    private static final Pattern TABLE = Pattern.compile("\\b(?:from|join|into|(?<!\\bfor\\s{1,20})(?<!\\bdo\\s{1,20})update)\\s+((?:" + NAME + "\\s*\\.\\s*)*)(" + NAME + ")");

    private final Map<String, String> ownerOf = new HashMap<>();

    public TableRules(Map<String, Set<String>> owners) {
        owners.forEach((module, tables) -> tables.forEach(table -> {
            String other = ownerOf.put(table.toLowerCase(Locale.ROOT), module);
            if (other != null) {
                throw new IllegalArgumentException(table + " belongs to " + other + " and to " + module);
            }
        }));
    }

    public static Set<String> tables(String sql) {
        // A space or an empty text stays, so that the words around it do not grow together.
        String code = NOISE.matcher(sql).replaceAll(" '' ").toLowerCase(Locale.ROOT);
        code = EXTRACT.matcher(code).replaceAll("extract(");
        Set<String> tables = new TreeSet<>();
        Matcher matcher = TABLE.matcher(code);
        while (matcher.find()) {
            tables.add(matcher.group(2).replace("\"", ""));
        }
        return tables;
    }

    public List<String> violations(List<Query> queries) {
        Set<String> violations = new TreeSet<>();
        for (Query query : queries) {
            for (String table : tables(query.sql())) {
                String owner = ownerOf.getOrDefault(table, "nobody");
                if (!owner.equals(query.module())) {
                    violations.add(query.module() + " uses " + table + ", which belongs to " + owner);
                }
            }
        }
        return List.copyOf(violations);
    }
}
