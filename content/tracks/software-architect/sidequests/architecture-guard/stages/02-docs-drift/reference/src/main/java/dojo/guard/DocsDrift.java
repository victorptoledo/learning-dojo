package dojo.guard;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Documentation as code, checked against the code it describes. See README.md. */
public final class DocsDrift {

    public record Edge(String from, String to) {}

    public static final List<String> ARC42 = List.of(
            "introduction and goals", "constraints", "context and scope", "solution strategy", "building block view",
            "runtime view", "deployment view", "crosscutting concepts", "architecture decisions",
            "quality requirements", "risks and technical debt", "glossary");

    public static final Map<String, List<Integer>> AUDIENCES = Map.of(
            "developer", List.of(1, 3, 4, 5, 8, 9, 12),
            "operations", List.of(1, 3, 7, 8, 10, 11),
            "management", List.of(1, 2, 4, 10, 11));

    private static final Pattern RELATION =
            Pattern.compile("^([A-Za-z][\\w-]*)\\s*->\\s*([A-Za-z][\\w-]*)\\s+\"([^\"]+)\"(?:\\s+\"([^\"]*)\")?$");

    private DocsDrift() {}

    public static Map<Edge, String> parseRelations(String dsl) {
        Map<Edge, String> relations = new LinkedHashMap<>();
        String[] lines = dsl.split("\n", -1);
        for (int i = 0; i < lines.length; i++) {
            String line = lines[i].strip();
            if (line.isEmpty() || line.startsWith("//")) {
                continue;
            }
            Matcher m = RELATION.matcher(line);
            if (!m.matches()) {
                throw new IllegalArgumentException("line " + (i + 1) + ": expected a -> b \"description\"");
            }
            Edge edge = new Edge(m.group(1), m.group(2));
            if (relations.putIfAbsent(edge, m.group(3)) != null) {
                throw new IllegalArgumentException("line " + (i + 1) + ": " + edge.from() + " -> " + edge.to() + " is already documented");
            }
        }
        return relations;
    }

    public static List<String> compare(Map<Edge, String> documented, Set<Edge> actual, Set<String> ignored) {
        TreeSet<String> findings = new TreeSet<>();
        for (Edge edge : actual) {
            if (!documented.containsKey(edge) && !ignored.contains(edge.to())) {
                findings.add("undocumented: " + edge.from() + " -> " + edge.to());
            }
        }
        for (Edge edge : documented.keySet()) {
            if (!actual.contains(edge)) {
                findings.add("stale: " + edge.from() + " -> " + edge.to() + " (\"" + documented.get(edge) + "\")");
            }
        }
        return List.copyOf(findings);
    }

    public static List<String> arc42Gaps(Map<Integer, String> sections, String audience) {
        List<Integer> needed = AUDIENCES.get(audience);
        if (needed == null) {
            throw new IllegalArgumentException("unknown audience " + audience);
        }
        List<String> gaps = new ArrayList<>();
        for (int number : needed) {
            String text = sections.getOrDefault(number, "").strip();
            if (text.isEmpty() || text.equalsIgnoreCase("TODO") || text.equalsIgnoreCase("TBD")) {
                gaps.add("section " + number + " (" + ARC42.get(number - 1) + ") is missing for " + audience);
            }
        }
        return gaps;
    }
}
