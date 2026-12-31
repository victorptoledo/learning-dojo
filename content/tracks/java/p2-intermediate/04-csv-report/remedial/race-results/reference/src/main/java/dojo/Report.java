package dojo;

import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.OptionalDouble;
import java.util.TreeMap;
import java.util.stream.Collectors;

/** Answers questions about a race. */
public final class Report {
    private Report() {}

    public static List<String> podium(List<Run> runs, int n) {
        return runs.stream()
                .sorted(Comparator.comparingInt(Run::seconds).thenComparing(Run::runner))
                .limit(n)
                .map(Run::runner)
                .toList();
    }

    public static Map<String, Integer> bestByClub(List<Run> runs) {
        return runs.stream().collect(Collectors.toMap(Run::club, Run::seconds, Math::min, TreeMap::new));
    }

    public static OptionalDouble averageSeconds(List<Run> runs) {
        return runs.stream().mapToInt(Run::seconds).average();
    }

    public static List<String> clubsWith(List<Run> runs, int atLeast) {
        return runs.stream()
                .collect(Collectors.groupingBy(Run::club, TreeMap::new, Collectors.counting()))
                .entrySet().stream()
                .filter(club -> club.getValue() >= atLeast)
                .map(Map.Entry::getKey)
                .toList();
    }
}
