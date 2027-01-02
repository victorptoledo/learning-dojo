package dojo;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.util.Arrays;
import java.util.List;
import java.util.Map;
import java.util.Random;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.junit.jupiter.api.Test;

class SchedulerGradingTest {
    private static final List<Job> JOBS = jobs("A 0 8, B 1 4, C 2 9, D 3 5");

    /** "A 0 8, B 1 4" is job A (arrival 0, burst 8) and job B (arrival 1, burst 4). */
    private static List<Job> jobs(String text) {
        return Arrays.stream(text.split(", ")).map(part -> part.split(" "))
                .map(p -> new Job(p[0], Integer.parseInt(p[1]), Integer.parseInt(p[2]))).toList();
    }

    /** A timeline in the same notation: name, start and end of each slice. */
    private static String show(List<Slice> timeline) {
        return timeline.stream().map(s -> s.name() + " " + s.start() + " " + s.end()).collect(Collectors.joining(", "));
    }

    @Test
    void fcfs_of_the_example() {
        assertEquals("A 0 8, B 8 12, C 12 21, D 21 26", show(Scheduler.fcfs(JOBS)));
    }

    @Test
    void fcfs_sorts_by_arrival_and_keeps_input_order_on_ties() {
        assertEquals("x 0 2, y 2 4, late 5 6", show(Scheduler.fcfs(jobs("late 5 1, x 0 2, y 0 2"))));
    }

    @Test
    void sjf_of_the_example() {
        assertEquals("A 0 8, B 8 12, D 12 17, C 17 26", show(Scheduler.sjf(JOBS)));
    }

    @Test
    void sjf_breaks_ties_by_arrival_then_input_order() {
        assertEquals("long 0 10, q 10 12, r 12 14, p 14 16",
                show(Scheduler.sjf(jobs("long 0 10, p 3 2, q 1 2, r 1 2"))));
    }

    @Test
    void srtf_preempts_when_a_shorter_job_arrives() {
        assertEquals("A 0 1, B 1 5, D 5 10, A 10 17, C 17 26", show(Scheduler.srtf(JOBS)));
    }

    @Test
    void srtf_does_not_preempt_for_an_equal_remaining_time() {
        assertEquals("a 0 4, b 4 6", show(Scheduler.srtf(jobs("a 0 4, b 2 2"))));
    }

    @Test
    void round_robin_of_the_example() {
        assertEquals("A 0 3, B 3 6, C 6 9, D 9 12, A 12 15, B 15 16, C 16 19, D 19 21, A 21 23, C 23 26",
                show(Scheduler.roundRobin(JOBS, 3)));
    }

    @Test
    void round_robin_queues_new_arrivals_before_the_preempted_job() {
        // b arrives exactly when a's quantum ends, so it runs before a continues
        assertEquals("a 0 2, b 2 4, a 4 6", show(Scheduler.roundRobin(jobs("a 0 4, b 2 2"), 2)));
    }

    @Test
    void round_robin_merges_a_job_that_keeps_the_cpu() {
        assertEquals("solo 0 7", show(Scheduler.roundRobin(jobs("solo 0 7"), 3)));
        assertEquals("a 0 2, b 2 8", show(Scheduler.roundRobin(jobs("a 0 2, b 0 6"), 2)));
    }

    @Test
    void round_robin_charges_switches_between_different_jobs() {
        assertEquals("A 0 2, B 3 5, A 6 8, B 9 10, A 11 12", show(Scheduler.roundRobin(jobs("A 0 5, B 0 3"), 2, 1)));
    }

    @Test
    void round_robin_has_no_switch_cost_after_idle_time() {
        assertEquals("a 0 2, b 10 13", show(Scheduler.roundRobin(jobs("a 0 2, b 10 3"), 5, 2)));
    }

    @Test
    void round_robin_arrivals_during_a_switch_join_the_queue() {
        // a 0-2, switch 2-3 (c arrives at 3, after b was chosen), b 3-5, switch, c 6-7
        assertEquals("a 0 2, b 3 5, c 6 7", show(Scheduler.roundRobin(jobs("a 0 2, b 0 2, c 3 1"), 2, 1)));
    }

    @Test
    void every_policy_handles_idle_gaps() {
        List<Job> jobs = jobs("a 2 1, b 9 2");
        for (var timeline : List.of(Scheduler.fcfs(jobs), Scheduler.sjf(jobs), Scheduler.srtf(jobs), Scheduler.roundRobin(jobs, 4))) {
            assertEquals("a 2 3, b 9 11", show(timeline));
        }
    }

    @Test
    void metrics_of_the_example() {
        Metrics m = Scheduler.metrics(JOBS, Scheduler.roundRobin(JOBS, 3));
        assertEquals(Map.of("A", 23, "B", 15, "C", 24, "D", 18), m.turnaround());
        assertEquals(Map.of("A", 15, "B", 11, "C", 15, "D", 13), m.waiting());
        assertEquals(Map.of("A", 0, "B", 2, "C", 4, "D", 6), m.response());
        Metrics shortest = Scheduler.metrics(JOBS, Scheduler.sjf(JOBS));
        assertEquals(List.of(14.25, 7.75), List.of(shortest.averageTurnaround(), shortest.averageWaiting()));
    }

    @Test
    void metrics_rejects_a_timeline_that_does_not_finish_a_job() {
        assertThrows(IllegalArgumentException.class, () -> Scheduler.metrics(JOBS, List.of(new Slice("A", 0, 8))));
    }

    @Test
    void invalid_input_is_rejected() {
        List<List<Job>> invalid = List.of(List.of(), jobs("a 0 0"), jobs("a -1 2"), jobs("a 0 1, a 1 1"));
        for (List<Job> jobs : invalid) {
            assertThrows(IllegalArgumentException.class, () -> Scheduler.fcfs(jobs), () -> "fcfs " + jobs);
            assertThrows(IllegalArgumentException.class, () -> Scheduler.sjf(jobs), () -> "sjf " + jobs);
            assertThrows(IllegalArgumentException.class, () -> Scheduler.srtf(jobs), () -> "srtf " + jobs);
            assertThrows(IllegalArgumentException.class, () -> Scheduler.roundRobin(jobs, 2), () -> "roundRobin " + jobs);
        }
        assertThrows(IllegalArgumentException.class, () -> Scheduler.roundRobin(JOBS, 0));
        assertThrows(IllegalArgumentException.class, () -> Scheduler.roundRobin(JOBS, -1));
        assertThrows(IllegalArgumentException.class, () -> Scheduler.roundRobin(JOBS, 2, -1));
    }

    private static List<Job> randomJobs(Random random) {
        return IntStream.range(0, 1 + random.nextInt(9))
                .mapToObj(i -> new Job("j" + i, random.nextInt(31), 1 + random.nextInt(12))).toList();
    }

    private static double waiting(List<Job> jobs, List<Slice> timeline) {
        return Scheduler.metrics(jobs, timeline).averageWaiting();
    }

    @Test
    void random_workloads_give_valid_timelines() {
        Random random = new Random(5);
        for (int round = 0; round < 300; round++) {
            List<Job> jobs = randomJobs(random);
            Map<String, Integer> arrival = jobs.stream().collect(Collectors.toMap(Job::name, Job::arrival));
            for (var timeline : List.of(Scheduler.fcfs(jobs), Scheduler.sjf(jobs), Scheduler.srtf(jobs),
                    Scheduler.roundRobin(jobs, 1 + random.nextInt(6), random.nextInt(3)))) {
                Slice before = null;
                for (Slice slice : timeline) {
                    assertTrue(slice.start() < slice.end() && slice.start() >= arrival.get(slice.name()), slice::toString);
                    if (before != null) {
                        assertTrue(before.end() <= slice.start(), "overlap: " + before + " " + slice);
                        assertFalse(before.name().equals(slice.name()) && before.end() == slice.start(), "unmerged: " + slice);
                    }
                    before = slice;
                }
                Scheduler.metrics(jobs, timeline);   // every job ran exactly its burst
            }
        }
    }

    @Test
    void srtf_has_the_lowest_average_waiting_time() {
        Random random = new Random(6);
        for (int round = 0; round < 300; round++) {
            List<Job> jobs = randomJobs(random);
            double best = waiting(jobs, Scheduler.srtf(jobs)) - 1e-9;
            assertTrue(best <= waiting(jobs, Scheduler.fcfs(jobs)), jobs::toString);
            assertTrue(best <= waiting(jobs, Scheduler.sjf(jobs)), jobs::toString);
            assertTrue(best <= waiting(jobs, Scheduler.roundRobin(jobs, 2)), jobs::toString);
        }
    }

    @Test
    void sjf_beats_fcfs_when_everyone_arrives_together() {
        Random random = new Random(9);
        for (int round = 0; round < 200; round++) {
            List<Job> jobs = IntStream.range(0, 2 + random.nextInt(7))
                    .mapToObj(i -> new Job("j" + i, 0, 1 + random.nextInt(20))).toList();
            assertTrue(waiting(jobs, Scheduler.sjf(jobs)) <= waiting(jobs, Scheduler.fcfs(jobs)), jobs::toString);
        }
    }
}
