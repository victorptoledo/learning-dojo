package dojo;

import java.time.Duration;
import java.time.Instant;
import java.util.Comparator;
import java.util.List;
import java.util.Set;
import java.util.function.IntPredicate;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

/** Finds out who still uses an old version. */
public class Sunset {
    private static final Pattern VERSION = Pattern.compile("/v([0-9]{1,6})(?:[/?].*)?");
    private static final Set<Integer> TRYING_DOORS = Set.of(401, 403, 404);

    public record Usage(String client, long calls, Instant lastCall) {}

    public enum Step {
        SWITCH_OFF,
        BROWN_OUT,
        CALL_THEM
    }

    public record Plan(Step step, List<String> clients) {}

    public static List<Usage> usage(List<Call> calls, int version) {
        return counted(calls, v -> v == version).stream()
                .collect(Collectors.groupingBy(Call::client))
                .entrySet().stream()
                .map(e -> new Usage(e.getKey(), e.getValue().size(), e.getValue().stream().map(Call::at).max(Comparator.naturalOrder()).orElseThrow()))
                .sorted(Comparator.comparingLong(Usage::calls).reversed().thenComparing(Usage::client))
                .toList();
    }

    public static Plan plan(List<Call> calls, int version, Instant today, int quietDays) {
        Instant quietSince = today.minus(Duration.ofDays(quietDays));
        List<Call> recent = calls.stream().filter(call -> call.at().isAfter(quietSince)).toList();
        Set<String> old = clients(recent, v -> v == version);
        Set<String> moving = clients(recent, v -> v > version);
        List<String> stuck = old.stream().filter(client -> !moving.contains(client)).sorted().toList();
        if (old.isEmpty()) {
            return new Plan(Step.SWITCH_OFF, List.of());
        }
        return stuck.isEmpty() ? new Plan(Step.BROWN_OUT, old.stream().sorted().toList()) : new Plan(Step.CALL_THEM, stuck);
    }

    private static Set<String> clients(List<Call> calls, IntPredicate version) {
        return counted(calls, version).stream().map(Call::client).collect(Collectors.toSet());
    }

    private static List<Call> counted(List<Call> calls, IntPredicate version) {
        return calls.stream().filter(call -> {
            Matcher path = VERSION.matcher(call.path());
            return path.matches() && version.test(Integer.parseInt(path.group(1))) && !TRYING_DOORS.contains(call.status());
        }).toList();
    }
}
