package dojo.deps;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Modules, their dependencies and layers, read from text; metrics, cycles and rules. */
public final class Architecture {

    private static final Pattern MODULE = Pattern.compile("module\\s+([a-z][a-z0-9-]*)\\s+abstract=(\\d+)\\s+total=(\\d+)");
    private static final Pattern EDGE = Pattern.compile("([a-z][a-z0-9-]*)\\s*->\\s*([a-z][a-z0-9-]*)");
    private static final Pattern LAYER = Pattern.compile("layer\\s+([a-z][a-z0-9-]*):((?:\\s+[a-z][a-z0-9-]*)+)");

    private record Module(int abstractTypes, int totalTypes) {
    }

    private final Map<String, Module> modules = new TreeMap<>();
    private final List<String[]> edges = new ArrayList<>();
    private final Map<String, Set<String>> out = new TreeMap<>();
    private final List<String> layers = new ArrayList<>();
    private final Map<String, Integer> layerOf = new HashMap<>();
    private boolean strict;

    private Architecture() {
    }

    public static Architecture parse(String text) {
        Architecture a = new Architecture();
        List<String> problems = new ArrayList<>();
        List<int[]> edgeLines = new ArrayList<>();
        List<String[]> layerLines = new ArrayList<>();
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
            } else if ((m = LAYER.matcher(line)).matches()) {
                layerLines.add(new String[] {String.valueOf(number), m.group(1), m.group(2).strip()});
            } else if (line.equals("layers strict")) {
                a.strict = true;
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
        for (String[] layer : layerLines) {
            if (a.layers.contains(layer[1])) {
                problems.add("line " + layer[0] + ": layer " + layer[1] + " is declared twice");
                continue;
            }
            a.layers.add(layer[1]);
            for (String name : layer[2].split("\\s+")) {
                if (!a.modules.containsKey(name)) {
                    problems.add("line " + layer[0] + ": unknown module " + name);
                } else if (a.layerOf.containsKey(name)) {
                    problems.add("line " + layer[0] + ": " + name + " is already in layer " + a.layers.get(a.layerOf.get(name)));
                } else {
                    a.layerOf.put(name, a.layers.size() - 1);
                }
            }
        }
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

    public List<List<String>> cycles() {
        // Tarjan's strongly connected components; a component of two or more modules is a cycle.
        Map<String, Integer> index = new HashMap<>();
        Map<String, Integer> low = new HashMap<>();
        List<String> stack = new ArrayList<>();
        Set<String> onStack = new LinkedHashSet<>();
        List<List<String>> components = new ArrayList<>();
        int[] counter = {0};
        for (String name : modules.keySet()) {
            if (!index.containsKey(name)) {
                connect(name, index, low, stack, onStack, components, counter);
            }
        }
        components.removeIf(component -> component.size() < 2);
        components.forEach(component -> component.sort(null));
        components.sort((x, y) -> x.getFirst().compareTo(y.getFirst()));
        return components;
    }

    private void connect(String v, Map<String, Integer> index, Map<String, Integer> low, List<String> stack,
            Set<String> onStack, List<List<String>> components, int[] counter) {
        index.put(v, counter[0]);
        low.put(v, counter[0]);
        counter[0]++;
        stack.add(v);
        onStack.add(v);
        for (String w : out.getOrDefault(v, Set.of())) {
            if (!index.containsKey(w)) {
                connect(w, index, low, stack, onStack, components, counter);
                low.put(v, Math.min(low.get(v), low.get(w)));
            } else if (onStack.contains(w)) {
                low.put(v, Math.min(low.get(v), index.get(w)));
            }
        }
        if (low.get(v).equals(index.get(v))) {
            List<String> component = new ArrayList<>();
            String w;
            do {
                w = stack.removeLast();
                onStack.remove(w);
                component.add(w);
            } while (!w.equals(v));
            components.add(component);
        }
    }

    public List<String> stableDependencyViolations() {
        List<String> result = new ArrayList<>();
        for (String[] edge : edges) {
            double from = round(instability(edge[0]));
            double to = round(instability(edge[1]));
            if (to > from) {
                result.add(edge[0] + " (I=" + format(from) + ") depends on less stable " + edge[1] + " (I=" + format(to) + ")");
            }
        }
        return result;
    }

    private static String format(double value) {
        return String.format(java.util.Locale.ROOT, "%.3f", value);
    }

    public List<String> layerViolations() {
        List<String> result = new ArrayList<>();
        if (layers.isEmpty()) {
            return result;
        }
        for (String[] edge : edges) {
            Integer from = layerOf.get(edge[0]);
            Integer to = layerOf.get(edge[1]);
            if (from == null || to == null) {
                continue;
            }
            String a = edge[0] + " (" + layers.get(from) + ")";
            String b = edge[1] + " (" + layers.get(to) + ")";
            if (to < from) {
                result.add(a + " depends on " + b + ": a lower layer depends on a higher one");
            } else if (strict && to > from + 1) {
                result.add(a + " skips " + layers.get(from + 1) + " to depend on " + b);
            }
        }
        for (String name : modules.keySet()) {
            if (!layerOf.containsKey(name)) {
                result.add(name + " is in no layer");
            }
        }
        return result;
    }

    /** Kept for callers that want the layers in order, top first. */
    public List<String> layers() {
        return List.copyOf(layers);
    }
}
