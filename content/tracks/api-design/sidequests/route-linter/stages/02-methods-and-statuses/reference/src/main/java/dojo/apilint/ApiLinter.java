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
    private static final Set<String> FLAGS = Set.of("problem", "paged");
    private static final Set<String> VERBS =
            Set.of("get", "create", "update", "delete", "remove", "add", "fetch", "list", "set", "make", "do");
    private static final Pattern STATUS = Pattern.compile("[1-5][0-9][0-9]");
    private static final Pattern KEBAB = Pattern.compile("[a-z0-9]+(-[a-z0-9]+)*");
    private static final Pattern CAMEL = Pattern.compile("[a-z][a-zA-Z0-9]*");

    private ApiLinter() {
    }

    private record Route(int line, String method, String path, List<String> segments, List<Integer> statuses,
            Set<String> flags) {

        boolean isParam(String segment) {
            return segment.startsWith("{") && segment.endsWith("}");
        }

        boolean hasParam() {
            return segments.stream().anyMatch(this::isParam);
        }

        boolean isCollection() {
            if (segments.isEmpty()) {
                return false;
            }
            String last = segments.getLast();
            return !isParam(last) && last.endsWith("s");
        }

        boolean any(int from, int to) {
            return statuses.stream().anyMatch(s -> s >= from && s <= to);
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
            statusRules(route, findings);
        }
        return findings;
    }

    private static Route parse(int number, String text) {
        String[] words = text.split("\\s+");
        if (words.length < 3 || !METHODS.contains(words[0]) || !words[1].startsWith("/")) {
            return null;
        }
        List<Integer> statuses = new ArrayList<>();
        Set<String> flags = new java.util.LinkedHashSet<>();
        for (int i = 2; i < words.length; i++) {
            if (STATUS.matcher(words[i]).matches() && flags.isEmpty()) {
                statuses.add(Integer.parseInt(words[i]));
            } else if (FLAGS.contains(words[i]) && !statuses.isEmpty()) {
                flags.add(words[i]);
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
        return new Route(number, words[0], path, segments, statuses, flags);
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

    private static void statusRules(Route route, List<Finding> findings) {
        int line = route.line();
        String method = route.method();
        List<Integer> statuses = route.statuses();
        if (!route.any(200, 299)) {
            findings.add(new Finding(line, "success", "no 2xx status: what does the client get when it works?"));
        }
        if (method.equals("GET") && !statuses.contains(200)) {
            findings.add(new Finding(line, "get-status", "GET must answer 200"));
        }
        if (method.equals("POST") && route.isCollection() && !statuses.contains(201)) {
            findings.add(new Finding(line, "post-create", "POST to a collection should answer 201 Created"));
        }
        if (method.equals("DELETE") && route.any(200, 299)
                && statuses.stream().noneMatch(s -> s == 200 || s == 202 || s == 204)) {
            findings.add(new Finding(line, "delete-status", "DELETE should answer 204, 200 or 202"));
        }
        if (route.hasParam() && !statuses.contains(404)) {
            findings.add(new Finding(line, "not-found", "a route with a {parameter} must declare 404"));
        }
        if (route.any(400, 599) && !route.flags().contains("problem")) {
            findings.add(new Finding(line, "problem-details", "error statuses must be problem details: add the problem flag"));
        }
        if (method.equals("GET") && route.isCollection() && !route.flags().contains("paged")) {
            findings.add(new Finding(line, "pagination", "a GET on a collection must be paged: add the paged flag"));
        }
    }
}
