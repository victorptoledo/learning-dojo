package dojo.lifecycle;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

/** Refuses the requests that would take the database down, before they reach it. See README.md. */
public final class QueryGuard {

    public record Limits(int defaultPageSize, int maxPageSize, Set<String> indexedFilters, Set<String> sortable,
                         Map<String, Integer> expandCost, int maxExpandDepth, int maxCost) {}

    public record Query(int pageSize, Map<String, String> filters, List<String> sort, List<String> expand, int cost) {}

    public record Checked(Query query, List<String> problems) {}

    private QueryGuard() {}

    public static Checked check(Map<String, String> params, Limits limits) {
        List<String> problems = new ArrayList<>();
        int pageSize = limits.defaultPageSize();
        Map<String, String> filters = new TreeMap<>();
        List<String> sort = List.of();
        List<String> expand = List.of();
        for (Map.Entry<String, String> param : new TreeMap<>(params).entrySet()) {
            String name = param.getKey();
            String value = param.getValue();
            if (name.equals("limit")) {
                Integer parsed = value.matches("\\d{1,9}") ? Integer.valueOf(value) : null;
                if (parsed == null || parsed < 1) {
                    problems.add("limit: must be a positive integer");
                } else if (parsed > limits.maxPageSize()) {
                    problems.add("limit: at most " + limits.maxPageSize());
                } else {
                    pageSize = parsed;
                }
            } else if (name.startsWith("filter[") && name.endsWith("]")) {
                String field = name.substring(7, name.length() - 1);
                if (limits.indexedFilters().contains(field)) {
                    filters.put(field, value);
                } else {
                    problems.add(name + ": not filterable (indexed fields: "
                            + String.join(", ", new TreeSet<>(limits.indexedFilters())) + ")");
                }
            } else if (name.equals("sort")) {
                sort = List.of(value.split(","));
                for (String key : sort) {
                    String field = key.startsWith("-") ? key.substring(1) : key;
                    if (!limits.sortable().contains(field)) {
                        problems.add("sort: cannot sort by " + field);
                    }
                }
            } else if (name.equals("expand")) {
                expand = List.of(value.split(","));
                for (String relation : expand) {
                    int depth = relation.split("\\.", -1).length;
                    if (!limits.expandCost().containsKey(relation)) {
                        problems.add("expand: unknown relation " + relation);
                    } else if (depth > limits.maxExpandDepth()) {
                        problems.add("expand: " + relation + " is deeper than " + limits.maxExpandDepth());
                    }
                }
            } else {
                problems.add(name + ": unknown parameter");
            }
        }
        if (!problems.isEmpty()) {
            return new Checked(null, problems);
        }
        int perItem = 1;
        for (String relation : expand) {
            perItem += limits.expandCost().get(relation);
        }
        int cost = pageSize * perItem;
        if (cost > limits.maxCost()) {
            return new Checked(null, List.of("cost " + cost + " is over the limit of " + limits.maxCost()
                    + " (ask for fewer items or expand less)"));
        }
        return new Checked(new Query(pageSize, filters, sort, expand, cost), List.of());
    }

    public static Response problem(List<String> problems) {
        StringBuilder body = new StringBuilder("{\"type\":\"https://api.dojo.example/problems/invalid-query\","
                + "\"title\":\"The query is not allowed\",\"status\":400,\"errors\":[");
        for (int i = 0; i < problems.size(); i++) {
            body.append(i == 0 ? "" : ",").append('"').append(escape(problems.get(i))).append('"');
        }
        body.append("]}");
        return new Response(400, Map.of("Content-Type", "application/problem+json"), body.toString());
    }

    private static String escape(String text) {
        return text.replace("\\", "\\\\").replace("\"", "\\\"");
    }
}
