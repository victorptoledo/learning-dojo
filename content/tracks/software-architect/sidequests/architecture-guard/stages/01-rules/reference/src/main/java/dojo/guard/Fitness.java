package dojo.guard;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.TreeSet;

/** Architecture fitness functions over a dependency list, and a ratchet for adopting them. See README.md. */
public final class Fitness {

    public record Verdict(boolean pass, List<String> added, List<String> fixed, Set<String> baseline) {}

    private Fitness() {}

    public static boolean matches(String pattern, String className) {
        if (pattern.endsWith("..")) {
            return className.startsWith(pattern.substring(0, pattern.length() - 1));
        }
        return pattern.equals(className);
    }

    public static List<Violation> check(List<Dependency> dependencies, List<Rule> rules) {
        List<Violation> violations = new ArrayList<>();
        for (Rule rule : rules) {
            TreeSet<String> found = new TreeSet<>();
            for (Dependency d : dependencies) {
                if (!matches(rule.from(), d.from())) {
                    continue;
                }
                boolean broken = switch (rule.kind()) {
                    case FORBID -> matches(rule.targets().get(0), d.to());
                    case ONLY -> !matches(rule.from(), d.to()) && rule.targets().stream().noneMatch(t -> matches(t, d.to()));
                };
                if (broken) {
                    found.add(d.from() + "\n" + d.to());
                }
            }
            for (String pair : found) {
                String[] ft = pair.split("\n");
                violations.add(new Violation(rule.name(), ft[0], ft[1]));
            }
        }
        return violations;
    }

    public static Verdict ratchet(Set<String> baseline, List<Violation> current) {
        TreeSet<String> now = new TreeSet<>();
        for (Violation v : current) {
            now.add(v.key());
        }
        List<String> added = now.stream().filter(k -> !baseline.contains(k)).toList();
        List<String> fixed = new TreeSet<>(baseline).stream().filter(k -> !now.contains(k)).toList();
        TreeSet<String> next = new TreeSet<>(baseline);
        next.retainAll(now);
        return new Verdict(added.isEmpty(), added, fixed, Set.copyOf(next));
    }
}
