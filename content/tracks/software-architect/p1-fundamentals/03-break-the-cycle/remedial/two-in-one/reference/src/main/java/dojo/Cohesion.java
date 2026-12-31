package dojo;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.TreeSet;
import java.util.stream.Collectors;

/** Finds out if a class is really one class. */
public class Cohesion {
    public static List<Set<String>> groups(List<Method> methods) {
        return groupsOf(methods).stream().map(Cohesion::names).toList();
    }

    public static Optional<String> advice(List<Method> methods) {
        List<List<Method>> groups = groupsOf(methods);
        if (groups.size() < 2) {
            return Optional.empty();
        }
        return Optional.of("split into " + groups.size() + ": "
                + groups.stream().map(group -> names(group) + " with " + fields(group)).collect(Collectors.joining("; ")));
    }

    private static Set<String> names(List<Method> group) {
        return group.stream().map(Method::name).collect(Collectors.toCollection(TreeSet::new));
    }

    private static String fields(List<Method> group) {
        String fields = group.stream().map(Method::fields).flatMap(Collection::stream).distinct().sorted().collect(Collectors.joining(", "));
        return fields.isEmpty() ? "no fields" : fields;
    }

    private static List<List<Method>> groupsOf(List<Method> methods) {
        List<List<Method>> groups = new ArrayList<>();
        for (Method method : methods) {
            if (!counts(method, methods)) {
                continue;
            }
            // The new method joins all groups that it touches to one.
            List<List<Method>> touched = groups.stream().filter(group -> group.stream().anyMatch(other -> together(method, other))).toList();
            List<Method> merged = new ArrayList<>(List.of(method));
            touched.forEach(merged::addAll);
            groups.removeAll(touched);
            groups.add(merged);
        }
        groups.sort(Comparator.comparing(group -> names(group).iterator().next()));
        return groups;
    }

    private static boolean together(Method a, Method b) {
        return a.calls().contains(b.name()) || b.calls().contains(a.name()) || a.fields().stream().anyMatch(b.fields()::contains);
    }

    private static boolean counts(Method method, List<Method> all) {
        if (method.name().equals("<init>")) {
            return false;
        }
        boolean called = all.stream().anyMatch(other -> !other.name().equals("<init>") && !other.equals(method) && other.calls().contains(method.name()));
        return called || !method.name().matches("(get|is|set).*") || method.fields().size() != 1 || !method.calls().isEmpty();
    }
}
