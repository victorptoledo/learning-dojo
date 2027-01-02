package dojo;

import java.util.List;

/** CPU scheduling policies on one core, and the metrics that compare them. */
public final class Scheduler {
    private Scheduler() {}

    /** First come, first served: arrival order, each job to completion. */
    public static List<Slice> fcfs(List<Job> jobs) {
        throw new UnsupportedOperationException("todo: write fcfs()");
    }

    /** Non-preemptive shortest job first; ties by arrival, then input order. */
    public static List<Slice> sjf(List<Job> jobs) {
        throw new UnsupportedOperationException("todo: write sjf()");
    }

    /** Preemptive shortest remaining time first; ties by arrival, then input order. */
    public static List<Slice> srtf(List<Job> jobs) {
        throw new UnsupportedOperationException("todo: write srtf()");
    }

    /** Round robin without a cost for switching. */
    public static List<Slice> roundRobin(List<Job> jobs, int quantum) {
        return roundRobin(jobs, quantum, 0);
    }

    /** Round robin with a time quantum and a cost for switching between different jobs. */
    public static List<Slice> roundRobin(List<Job> jobs, int quantum, int switchCost) {
        throw new UnsupportedOperationException("todo: write roundRobin()");
    }

    /** Turnaround, waiting and response time of every job in a timeline. */
    public static Metrics metrics(List<Job> jobs, List<Slice> timeline) {
        throw new UnsupportedOperationException("todo: write metrics()");
    }
}
