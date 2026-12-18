package dojo.guard;

import java.util.List;
import java.util.Set;

/** Architecture fitness functions over a dependency list, and a ratchet for adopting them. See README.md. */
public final class Fitness {

    public record Verdict(boolean pass, List<String> added, List<String> fixed, Set<String> baseline) {}

    private Fitness() {}

    public static boolean matches(String pattern, String className) {
        throw new UnsupportedOperationException("todo: write matches");
    }

    public static List<Violation> check(List<Dependency> dependencies, List<Rule> rules) {
        throw new UnsupportedOperationException("todo: write check");
    }

    public static Verdict ratchet(Set<String> baseline, List<Violation> current) {
        throw new UnsupportedOperationException("todo: write ratchet");
    }
}
