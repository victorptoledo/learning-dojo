package dojo.guard;

import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/** Checks a set of ADRs for a consistent lifecycle and builds their index. See README.md. */
public final class AdrLog {

    private AdrLog() {}

    public static List<String> check(List<Adr> adrs, LocalDate today, int staleDays) {
        List<String> problems = new ArrayList<>();
        Map<Integer, Adr> byNumber = new TreeMap<>();
        for (Adr adr : adrs) {
            if (byNumber.putIfAbsent(adr.number(), adr) != null) {
                problems.add("ADR " + adr.number() + " is used twice");
            }
        }
        Map<Integer, Integer> supersededBy = supersededBy(byNumber);
        for (Adr adr : byNumber.values()) {
            for (int old : adr.supersedes()) {
                Adr target = byNumber.get(old);
                if (target == null) {
                    problems.add("ADR " + adr.number() + " supersedes unknown ADR " + old);
                } else {
                    if (!target.status().equals("Superseded")) {
                        problems.add("ADR " + old + " is superseded by ADR " + adr.number() + " but says " + target.status());
                    }
                    if (target.date().isAfter(adr.date())) {
                        problems.add("ADR " + adr.number() + " supersedes ADR " + old + ", which is newer");
                    }
                }
            }
            if (adr.status().equals("Superseded") && !supersededBy.containsKey(adr.number())) {
                problems.add("ADR " + adr.number() + " says Superseded but nothing supersedes it");
            }
            long age = ChronoUnit.DAYS.between(adr.date(), today);
            if (adr.status().equals("Proposed") && age > staleDays) {
                problems.add("ADR " + adr.number() + " has been proposed for " + age + " days");
            }
        }
        return problems;
    }

    private static Map<Integer, Integer> supersededBy(Map<Integer, Adr> byNumber) {
        Map<Integer, Integer> by = new TreeMap<>();
        for (Adr adr : byNumber.values()) {
            for (int old : adr.supersedes()) {
                by.putIfAbsent(old, adr.number());
            }
        }
        return by;
    }

    public static List<String> index(List<Adr> adrs) {
        Map<Integer, Adr> byNumber = new TreeMap<>();
        for (Adr adr : adrs) {
            byNumber.putIfAbsent(adr.number(), adr);
        }
        Map<Integer, Integer> by = supersededBy(byNumber);
        List<String> lines = new ArrayList<>(List.of("| # | Decision | Status |", "| --- | --- | --- |"));
        byNumber.values().stream().sorted(Comparator.comparingInt(Adr::number)).forEach(adr -> {
            String status = by.containsKey(adr.number()) ? "Superseded by " + by.get(adr.number()) : adr.status();
            lines.add("| " + adr.number() + " | " + adr.title() + " | " + status + " |");
        });
        return lines;
    }
}
