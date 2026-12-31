package dojo;

import java.util.List;
import java.util.Map;
import java.util.OptionalDouble;

/** Answers questions about a race. */
public final class Report {
    private Report() {}

    public static List<String> podium(List<Run> runs, int n) {
        throw new UnsupportedOperationException("todo podium of " + n + " in " + runs.size());
    }

    public static Map<String, Integer> bestByClub(List<Run> runs) {
        throw new UnsupportedOperationException("todo bestByClub of " + runs.size());
    }

    public static OptionalDouble averageSeconds(List<Run> runs) {
        throw new UnsupportedOperationException("todo averageSeconds of " + runs.size());
    }

    public static List<String> clubsWith(List<Run> runs, int atLeast) {
        throw new UnsupportedOperationException("todo clubs with " + atLeast + " in " + runs.size());
    }
}
