package dojo;

import dojo.Decision.Status;
import java.time.DateTimeException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.SortedSet;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/** Reads and checks decision records. */
public class DecisionLog {
    private static final Pattern FILE = Pattern.compile(
            "\\s*# (\\d{1,6})\\. (\\S[^\\n]*)\\n(.*?)\\n## Context\\n(.*?)\\n## Decision\\n(.*?)\\n## Consequences\\n(.*)", Pattern.DOTALL);
    private static final Map<String, Status> STATUS =
            Map.of("Proposed", Status.PROPOSED, "Accepted", Status.ACCEPTED, "Rejected", Status.REJECTED, "Replaced", Status.REPLACED);

    public static Decision parse(String text) {
        Matcher file = FILE.matcher(text.replace("\r\n", "\n"));
        if (!file.matches() || Stream.of(4, 5, 6).anyMatch(part -> file.group(part).isBlank())) {
            throw new IllegalArgumentException("a title, Context, Decision and Consequences, please");
        }
        Map<String, String> head = new HashMap<>();
        file.group(3).lines().filter(line -> line.contains(":")).map(line -> line.split(":", 2)).forEach(line -> head.put(line[0].strip(), line[1].strip()));
        Status status = STATUS.get(head.getOrDefault("Status", ""));
        if (status == null) {
            throw new IllegalArgumentException("unknown status");
        }
        try {
            return new Decision(Integer.parseInt(file.group(1)), file.group(2).strip(), status, LocalDate.parse(head.getOrDefault("Date", "")), numbers(head.get("Replaces")));
        } catch (DateTimeException e) {
            throw new IllegalArgumentException("unknown date", e);
        }
    }

    private static SortedSet<Integer> numbers(String text) {
        SortedSet<Integer> numbers = new TreeSet<>();
        if (text != null) {
            Stream.of(text.split(",")).map(String::strip).map(Integer::valueOf).forEach(numbers::add);
        }
        return numbers;
    }

    /** The smallest accepted decision that replaces this one. */
    private static Optional<Integer> replacedBy(int number, List<Decision> log) {
        return log.stream().filter(d -> d.status() == Status.ACCEPTED && d.replaces().contains(number)).map(Decision::number).min(Comparator.naturalOrder());
    }

    public static List<String> problems(List<Decision> log) {
        TreeMap<Integer, List<Decision>> byNumber = new TreeMap<>();
        log.forEach(d -> byNumber.computeIfAbsent(d.number(), n -> new ArrayList<>()).add(d));
        List<String> problems = new ArrayList<>();
        byNumber.forEach((number, same) -> {
            if (same.size() > 1) {
                problems.add(number + " is there twice");
            } else {
                check(same.getFirst(), byNumber, log, problems);
            }
        });
        return problems;
    }

    private static void check(Decision decision, Map<Integer, List<Decision>> byNumber, List<Decision> log, List<String> problems) {
        int number = decision.number();
        List<Decision> before = byNumber.get(number - 1);
        if (before == null && number > 1) {
            problems.add(number + " comes after a gap: " + (number - 1) + " is missing");
        }
        if (before != null && decision.date().isBefore(before.getFirst().date())) {
            problems.add(number + " is older than " + (number - 1));
        }
        for (int old : decision.replaces()) {
            if (!byNumber.containsKey(old)) {
                problems.add(number + " replaces " + old + ", which does not exist");
            } else if (old >= number) {
                problems.add(number + " replaces " + old + ", which is newer");
            }
        }
        Optional<Integer> newer = replacedBy(number, log);
        if (newer.isPresent() && decision.status() != Status.REPLACED) {
            problems.add(number + " must have the status Replaced: see " + newer.get());
        }
        if (newer.isEmpty() && decision.status() == Status.REPLACED) {
            problems.add(number + " has the status Replaced, but by what?");
        }
    }

    public static List<Decision> inForce(List<Decision> log) {
        return log.stream()
                .filter(d -> d.status() == Status.ACCEPTED && replacedBy(d.number(), log).isEmpty())
                .sorted(Comparator.comparingInt(Decision::number))
                .toList();
    }
}
