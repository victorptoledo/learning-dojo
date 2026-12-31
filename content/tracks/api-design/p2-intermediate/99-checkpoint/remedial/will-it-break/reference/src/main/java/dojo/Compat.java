package dojo;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;

/** Finds changes that break clients. */
public class Compat {
    public static List<String> breaking(Shape before, Shape after) {
        List<String> problems = new ArrayList<>();
        compare(problems, "request", before.request(), after.request());
        compare(problems, "response", before.response(), after.response());
        return problems;
    }

    public static boolean needsMajor(Shape before, Shape after) {
        return !breaking(before, after).isEmpty();
    }

    private static void compare(List<String> problems, String side, Map<String, Field> before, Map<String, Field> after) {
        boolean request = side.equals("request");
        Set<String> names = new TreeSet<>(before.keySet());
        names.addAll(after.keySet());
        for (String name : names) {
            field(request, before.get(name), after.get(name)).forEach(text -> problems.add(side + "." + name + ": " + text));
        }
    }

    private static List<String> field(boolean request, Field before, Field after) {
        if (before == null) {
            return request && after.required() ? List.of("new required field") : List.of();
        }
        if (after == null) {
            return List.of("removed");
        }
        if (!before.type().equals(after.type())) {
            return List.of("type " + before.type() + " became " + after.type());
        }
        List<String> problems = new ArrayList<>();
        if (request && !before.required() && after.required()) {
            problems.add("became required");
        }
        if (!request && before.required() && !after.required()) {
            problems.add("became optional");
        }
        // A client may still send old values, and it does not know new ones.
        String surprise = request ? minus(before.values(), after.values()) : minus(after.values(), before.values());
        if (!surprise.isEmpty()) {
            problems.add((request ? "no longer accepts " : "can now be ") + surprise);
        }
        return problems;
    }

    /** What is in the first set and not in the second one. An empty set has every value. */
    private static String minus(Set<String> some, Set<String> others) {
        if (others.isEmpty()) {
            return "";
        }
        if (some.isEmpty()) {
            return "every value";
        }
        Set<String> rest = new TreeSet<>(some);
        rest.removeAll(others);
        return String.join(", ", rest);
    }
}
