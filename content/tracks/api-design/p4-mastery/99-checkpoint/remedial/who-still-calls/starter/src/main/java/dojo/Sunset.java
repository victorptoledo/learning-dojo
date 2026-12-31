package dojo;

import java.time.Instant;
import java.util.List;

/** Finds out who still uses an old version. */
public class Sunset {
    public record Usage(String client, long calls, Instant lastCall) {}

    public enum Step {
        SWITCH_OFF,
        BROWN_OUT,
        CALL_THEM
    }

    public record Plan(Step step, List<String> clients) {}

    public static List<Usage> usage(List<Call> calls, int version) {
        throw new UnsupportedOperationException("todo usage");
    }

    public static Plan plan(List<Call> calls, int version, Instant today, int quietDays) {
        throw new UnsupportedOperationException("todo plan");
    }
}
