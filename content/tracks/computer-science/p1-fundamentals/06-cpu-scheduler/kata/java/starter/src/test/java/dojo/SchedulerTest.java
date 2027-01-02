package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class SchedulerTest {
    private static final List<Job> JOBS =
            List.of(new Job("A", 0, 8), new Job("B", 1, 4), new Job("C", 2, 9), new Job("D", 3, 5));

    @Test
    void fcfs_runs_jobs_in_arrival_order() {
        assertEquals(
                List.of(new Slice("A", 0, 8), new Slice("B", 8, 12), new Slice("C", 12, 21), new Slice("D", 21, 26)),
                Scheduler.fcfs(JOBS));
    }

    @Test
    void fcfs_metrics() {
        Metrics result = Scheduler.metrics(JOBS, Scheduler.fcfs(JOBS));
        assertEquals(Map.of("A", 8, "B", 11, "C", 19, "D", 23), result.turnaround());
        assertEquals(8.75, result.averageWaiting());
    }
}
