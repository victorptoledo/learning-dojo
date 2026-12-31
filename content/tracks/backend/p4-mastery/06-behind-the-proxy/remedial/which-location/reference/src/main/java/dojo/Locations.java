package dojo;

import dojo.Location.Kind;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.regex.Pattern;

/** Finds the rule for an address in the way that nginx does it. */
public class Locations {
    private record Regex(Pattern pattern, String target) {}

    private final Map<String, String> exact = new HashMap<>();
    private final Map<String, Location> prefixes = new HashMap<>();
    private final List<Regex> regexes = new ArrayList<>();

    public Locations(List<Location> locations) {
        for (Location location : locations) {
            Object before = switch (location.kind()) {
                case EXACT -> exact.put(location.pattern(), location.target());
                case PREFIX, STRONG_PREFIX -> prefixes.put(location.pattern(), location);
                case REGEX -> addRegex(location, 0);
                case REGEX_ANY_CASE -> addRegex(location, Pattern.CASE_INSENSITIVE);
            };
            if (before != null) {
                throw new IllegalArgumentException("location " + location.pattern() + " is there twice");
            }
        }
    }

    private Object addRegex(Location location, int flags) {
        regexes.add(new Regex(Pattern.compile(location.pattern(), flags), location.target()));
        return null;
    }

    public Optional<String> target(String url) {
        return clean(url.split("[?#]", 2)[0]).flatMap(this::find);
    }

    private Optional<String> find(String path) {
        if (exact.containsKey(path)) {
            return Optional.of(exact.get(path));
        }
        Optional<Location> prefix = prefixes.values().stream()
                .filter(location -> path.startsWith(location.pattern()))
                .max(Comparator.comparingInt(location -> location.pattern().length()));
        if (prefix.isPresent() && prefix.get().kind() == Kind.STRONG_PREFIX) {
            return prefix.map(Location::target);
        }
        return regexes.stream().filter(regex -> regex.pattern().matcher(path).find()).map(Regex::target).findFirst()
                .or(() -> prefix.map(Location::target));
    }

    /** Empty when the path leaves the root. */
    private static Optional<String> clean(String path) {
        if (!path.startsWith("/")) {
            return Optional.empty();
        }
        Deque<String> parts = new ArrayDeque<>();
        String[] steps = path.split("/", -1);
        for (String step : steps) {
            if (step.equals("..")) {
                if (parts.pollLast() == null) {
                    return Optional.empty();
                }
            } else if (!step.isEmpty() && !step.equals(".")) {
                parts.addLast(step);
            }
        }
        String last = steps[steps.length - 1];
        boolean folder = last.isEmpty() || last.equals(".") || last.equals("..");
        return Optional.of("/" + String.join("/", parts) + (folder && !parts.isEmpty() ? "/" : ""));
    }
}
