package dojo.apilint;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.regex.Pattern;

/** Checks a list of routes against the design rules of the API Design track. */
public final class ApiLinter {

    private static final Set<String> METHODS = Set.of("GET", "POST", "PUT", "PATCH", "DELETE");
    private static final Set<String> VERBS =
            Set.of("get", "create", "update", "delete", "remove", "add", "fetch", "list", "set", "make", "do");
    private static final Pattern STATUS = Pattern.compile("[1-5][0-9][0-9]");
    private static final Pattern KEBAB = Pattern.compile("[a-z0-9]+(-[a-z0-9]+)*");
    private static final Pattern CAMEL = Pattern.compile("[a-z][a-zA-Z0-9]*");

    private ApiLinter() {
    }

    private record Route(int line, String method, String path, List<String> segments, List<Integer> statuses) {

        boolean isParam(String segment) {
            return segment.startsWith("{") && segment.endsWith("}");
        }
    }

    public static List<Finding> lint(String spec) {
        List<Finding> findings = new ArrayList<>();
        Map<String, Integer> seen = new HashMap<>();
        String[] lines = spec.split("\n", -1);
        for (int index = 0; index < lines.length; index++) {
            int number = index + 1;
            String text = lines[index].strip();
            int hash = text.indexOf('#');
            if (hash >= 0) {
                text = text.substring(0, hash).strip();
            }
            if (text.isEmpty()) {
                continue;
            }
            Route route = parse(number, text);
            if (route == null) {
                findings.add(new Finding(number, "syntax", "expected 'METHOD /path STATUS...'"));
                continue;
            }
            urlRules(route, findings);
            String key = route.method() + " " + route.path().replaceAll("\\{[^}/]*}", "{}");
            Integer earlier = seen.putIfAbsent(key, number);
            if (earlier != null) {
                findings.add(new Finding(number, "duplicate-route", key + " is already defined on line " + earlier));
            }
        }
        return findings;
    }

    private static Route parse(int number, String text) {
        String[] words = text.split("\\s+");
        if (words.length < 3 || !METHODS.contains(words[0]) || !words[1].startsWith("/")) {
            return null;
        }
        List<Integer> statuses = new ArrayList<>();
        for (int i = 2; i < words.length; i++) {
            if (STATUS.matcher(words[i]).matches()) {
                statuses.add(Integer.parseInt(words[i]));
            } else {
                return null;
            }
        }
        if (statuses.isEmpty()) {
            return null;
        }
        String path = words[1];
        List<String> segments = new ArrayList<>();
        for (String segment : path.split("/")) {
            if (!segment.isEmpty()) {
                segments.add(segment);
            }
        }
        return new Route(number, words[0], path, segments, statuses);
    }

    private static String firstWord(String segment) {
        String first = segment.split("-")[0];
        return first.split("(?=[A-Z])")[0].toLowerCase();
    }

    private static void urlRules(Route route, List<Finding> findings) {
        int line = route.line();
        if (route.path().length() > 1 && route.path().endsWith("/")) {
            findings.add(new Finding(line, "trailing-slash", "the path ends with /"));
        }
        List<String> segments = route.segments();
        for (int i = 0; i < segments.size(); i++) {
            String segment = segments.get(i);
            if (route.isParam(segment)) {
                String name = segment.substring(1, segment.length() - 1);
                if (!CAMEL.matcher(name).matches()) {
                    findings.add(new Finding(line, "param-name", "parameter '" + segment + "' is not lowerCamelCase"));
                }
                continue;
            }
            if (segment.contains(".")) {
                findings.add(new Finding(line, "file-extension", "segment '" + segment + "' has a file extension"));
            } else if (!KEBAB.matcher(segment).matches()) {
                findings.add(new Finding(line, "kebab-case", "segment '" + segment + "' is not kebab-case"));
            }
            if (VERBS.contains(firstWord(segment))) {
                findings.add(new Finding(line, "no-verbs",
                        "segment '" + segment + "' is a verb: name the resource, let the method be the verb"));
            }
            boolean holdsItems = i + 1 < segments.size() && route.isParam(segments.get(i + 1));
            if (holdsItems && !segment.endsWith("s")) {
                findings.add(new Finding(line, "plural-collections", "'" + segment + "' holds items: use a plural noun"));
            }
        }
        long params = segments.stream().filter(route::isParam).count();
        if (params > 2) {
            findings.add(new Finding(line, "nesting", "nested deeper than two levels: link to the inner resource instead"));
        }
    }
}
