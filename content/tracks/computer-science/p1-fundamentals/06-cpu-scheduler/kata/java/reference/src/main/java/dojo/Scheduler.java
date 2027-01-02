package dojo;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Deque;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/** CPU scheduling policies on one core, and the metrics that compare them. */
public final class Scheduler {
    private Scheduler() {}

    /** First come, first served: arrival order, each job to completion. */
    public static List<Slice> fcfs(List<Job> jobs) {
        return runToCompletion(jobs, Comparator.comparingInt(Job::arrival));
    }

    /** Non-preemptive shortest job first; ties by arrival, then input order. */
    public static List<Slice> sjf(List<Job> jobs) {
        return runToCompletion(jobs, Comparator.comparingInt(Job::burst).thenComparingInt(Job::arrival));
    }

    /** Preemptive shortest remaining time first; ties by arrival, then input order. */
    public static List<Slice> srtf(List<Job> jobs) {
        check(jobs);
        Map<Job, Integer> remaining = new LinkedHashMap<>();   // keeps the input order
        jobs.forEach(job -> remaining.put(job, job.burst()));
        List<Slice> timeline = new ArrayList<>();
        int t = 0;
        while (!remaining.isEmpty()) {
            int now = t;
            int nextArrival = remaining.keySet().stream()
                    .mapToInt(Job::arrival).filter(arrival -> arrival > now).min().orElse(Integer.MAX_VALUE);
            Optional<Job> ready = remaining.keySet().stream()
                    .filter(job -> job.arrival() <= now)
                    .min(Comparator.<Job>comparingInt(remaining::get).thenComparingInt(Job::arrival));
            if (ready.isEmpty()) {
                t = nextArrival;
                continue;
            }
            Job job = ready.get();
            // run until it finishes or until somebody arrives: nothing can change before
            int until = Math.min(t + remaining.get(job), nextArrival);
            add(timeline, job, t, until);   // your append-and-merge helper
            int left = remaining.get(job) - (until - t);
            if (left == 0) {
                remaining.remove(job);
            } else {
                remaining.put(job, left);
            }
            t = until;
        }
        return timeline;
    }

    /** Round robin without a cost for switching. */
    public static List<Slice> roundRobin(List<Job> jobs, int quantum) {
        return roundRobin(jobs, quantum, 0);
    }

    /** Round robin with a time quantum and a cost for switching between different jobs. */
    public static List<Slice> roundRobin(List<Job> jobs, int quantum, int switchCost) {
        check(jobs);
        if (quantum <= 0 || switchCost < 0) {
            throw new IllegalArgumentException("the quantum must be positive and the switch cost not negative");
        }
        Map<Job, Integer> remaining = new HashMap<>();
        jobs.forEach(job -> remaining.put(job, job.burst()));
        Deque<Job> arriving = new ArrayDeque<>(jobs.stream().sorted(Comparator.comparingInt(Job::arrival)).toList());
        Deque<Job> queue = new ArrayDeque<>();
        List<Slice> timeline = new ArrayList<>();
        int t = 0;
        Job last = null;
        while (!queue.isEmpty() || !arriving.isEmpty()) {
            if (queue.isEmpty()) {
                t = arriving.element().arrival();
                last = null;   // the first job, or the CPU was idle
                admit(arriving, queue, t);
            }
            Job job = queue.remove();
            if (last != null && last != job) {
                t += switchCost;
                admit(arriving, queue, t);
            }
            int run = Math.min(quantum, remaining.get(job));
            add(timeline, job, t, t + run);
            t += run;
            admit(arriving, queue, t);
            if (remaining.merge(job, -run, Integer::sum) > 0) {
                queue.add(job);
            }
            last = job;
        }
        return timeline;
    }

    /** Turnaround, waiting and response time of every job in a timeline. */
    public static Metrics metrics(List<Job> jobs, List<Slice> timeline) {
        Map<String, Integer> turnaround = new LinkedHashMap<>();
        Map<String, Integer> waiting = new LinkedHashMap<>();
        Map<String, Integer> response = new LinkedHashMap<>();
        for (Job job : jobs) {
            List<Slice> slices = timeline.stream().filter(slice -> slice.name().equals(job.name())).toList();
            if (slices.stream().mapToInt(slice -> slice.end() - slice.start()).sum() != job.burst()) {
                throw new IllegalArgumentException("the timeline does not run " + job.name() + " for its whole burst");
            }
            int total = slices.stream().mapToInt(Slice::end).max().orElseThrow() - job.arrival();
            turnaround.put(job.name(), total);
            waiting.put(job.name(), total - job.burst());
            response.put(job.name(), slices.stream().mapToInt(Slice::start).min().orElseThrow() - job.arrival());
        }
        return new Metrics(turnaround, waiting, response);
    }

    /** Whenever the CPU is free, the first ready job in the given order runs to completion. */
    private static List<Slice> runToCompletion(List<Job> jobs, Comparator<Job> order) {
        check(jobs);
        List<Job> pending = new ArrayList<>(jobs);
        List<Slice> timeline = new ArrayList<>();
        int t = 0;
        while (!pending.isEmpty()) {
            t = Math.max(t, pending.stream().mapToInt(Job::arrival).min().orElseThrow());
            int now = t;
            Job job = pending.stream().filter(candidate -> candidate.arrival() <= now).min(order).orElseThrow();
            pending.remove(job);
            add(timeline, job, t, t + job.burst());
            t += job.burst();
        }
        return timeline;
    }

    private static void admit(Deque<Job> arriving, Deque<Job> queue, int now) {
        while (!arriving.isEmpty() && arriving.element().arrival() <= now) {
            queue.add(arriving.remove());
        }
    }

    /** Appends a slice, merging it with the previous one when the same job just continues. */
    private static void add(List<Slice> timeline, Job job, int start, int end) {
        Slice last = timeline.isEmpty() ? null : timeline.getLast();
        if (last != null && last.name().equals(job.name()) && last.end() == start) {
            timeline.set(timeline.size() - 1, new Slice(job.name(), last.start(), end));
        } else {
            timeline.add(new Slice(job.name(), start, end));
        }
    }

    private static void check(List<Job> jobs) {
        if (jobs.isEmpty()) {
            throw new IllegalArgumentException("no jobs");
        }
        Set<String> names = new HashSet<>();
        for (Job job : jobs) {
            if (!names.add(job.name()) || job.arrival() < 0 || job.burst() <= 0) {
                throw new IllegalArgumentException("repeated name or invalid times: " + job);
            }
        }
    }
}
