package dojo.deps;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Modules and their dependencies, read from text; and their metrics. */
public final class Architecture {

    private static final Pattern MODULE = Pattern.compile("module\\s+([a-z][a-z0-9-]*)\\s+abstract=(\\d+)\\s+total=(\\d+)");
    private static final Pattern EDGE = Pattern.compile("([a-z][a-z0-9-]*)\\s*->\\s*([a-z][a-z0-9-]*)");

    private record Module(int abstractTypes, int totalTypes) {
    }

    private final Map<String, Module> modules = new TreeMap<>();
    private final List<String[]> edges = new ArrayList<>();
    private final Map<String, Set<String>> out = new TreeMap<>();

    private Architecture() {
    }

    public static Architecture parse(String text) {
        Architecture a = new Architecture();
        List<String> problems = new ArrayList<>();
        List<int[]> edgeLines = new ArrayList<>();
        String[] lines = text.split("\n", -1);
        for (int i = 0; i < lines.length; i++) {
            int number = i + 1;
            String line = lines[i].strip();
            int hash = line.indexOf('#');
            if (hash >= 0) {
                line = line.substring(0, hash).strip();
            }
            if (line.isEmpty()) {
                continue;
            }
            Matcher m;
            if ((m = MODULE.matcher(line)).matches()) {
                int abs = Integer.parseInt(m.group(2));
                int total = Integer.parseInt(m.group(3));
                if (a.modules.containsKey(m.group(1))) {
                    problems.add("line " + number + ": module " + m.group(1) + " is declared twice");
                } else if (total < 1 || abs > total) {
                    problems.add("line " + number + ": " + m.group(1) + " needs 1 <= total and abstract <= total");
                } else {
                    a.modules.put(m.group(1), new Module(abs, total));
                }
            } else if ((m = EDGE.matcher(line)).matches()) {
                if (m.group(1).equals(m.group(2))) {
                    problems.add("line " + number + ": " + m.group(1) + " depends on itself");
                } else {
                    a.edges.add(new String[] {m.group(1), m.group(2)});
                    edgeLines.add(new int[] {number});
                }
            } else {
                problems.add("line " + number + ": cannot read '" + line + "'");
            }
        }
        List<String[]> known = new ArrayList<>();
        for (int i = 0; i < a.edges.size(); i++) {
            String[] edge = a.edges.get(i);
            boolean ok = true;
            for (String name : edge) {
                if (!a.modules.containsKey(name)) {
                    problems.add("line " + edgeLines.get(i)[0] + ": unknown module " + name);
                    ok = false;
                }
            }
            if (ok && a.out.computeIfAbsent(edge[0], k -> new LinkedHashSet<>()).add(edge[1])) {
                known.add(edge);
            }
        }
        a.edges.clear();
        a.edges.addAll(known);
        if (a.modules.isEmpty()) {
            problems.add("no modules");
        }
        if (!problems.isEmpty()) {
            throw new ArchitectureException(problems);
        }
        return a;
    }

    private static double round(double value) {
        return Math.round(value * 1000) / 1000.0;
    }

    private int efferent(String name) {
        return out.getOrDefault(name, Set.of()).size();
    }

    private int afferent(String name) {
        return (int) out.values().stream().filter(targets -> targets.contains(name)).count();
    }

    private double instability(String name) {
        int ca = afferent(name);
        int ce = efferent(name);
        return ca + ce == 0 ? 0.0 : (double) ce / (ca + ce);
    }

    public List<ModuleMetrics> metrics() {
        List<ModuleMetrics> result = new ArrayList<>();
        for (var entry : modules.entrySet()) {
            String name = entry.getKey();
            double i = instability(name);
            double abs = (double) entry.getValue().abstractTypes() / entry.getValue().totalTypes();
            result.add(new ModuleMetrics(name, afferent(name), efferent(name), round(i), round(abs),
                    round(Math.abs(abs + i - 1))));
        }
        return result;
    }
}
