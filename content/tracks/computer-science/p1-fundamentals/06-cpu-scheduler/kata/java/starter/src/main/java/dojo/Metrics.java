package dojo;

import java.util.Map;

/** What every job experienced, by job name. */
public record Metrics(Map<String, Integer> turnaround, Map<String, Integer> waiting, Map<String, Integer> response) {
    public double averageTurnaround() {
        return average(turnaround);
    }

    public double averageWaiting() {
        return average(waiting);
    }

    public double averageResponse() {
        return average(response);
    }

    private static double average(Map<String, Integer> times) {
        return times.values().stream().mapToInt(Integer::intValue).average().orElse(0);
    }
}
