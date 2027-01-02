namespace Dojo;

/// <summary>CPU scheduling policies on one core, and the metrics that compare them.</summary>
public static class Scheduler
{
    /// <summary>First come, first served: arrival order, each job to completion.</summary>
    public static IReadOnlyList<Slice> Fcfs(IReadOnlyList<Job> jobs)
    {
        throw new NotImplementedException("todo write Fcfs()");
    }

    /// <summary>Non-preemptive shortest job first; ties by arrival, then input order.</summary>
    public static IReadOnlyList<Slice> Sjf(IReadOnlyList<Job> jobs)
    {
        throw new NotImplementedException("todo write Sjf()");
    }

    /// <summary>Preemptive shortest remaining time first; ties by arrival, then input order.</summary>
    public static IReadOnlyList<Slice> Srtf(IReadOnlyList<Job> jobs)
    {
        throw new NotImplementedException("todo write Srtf()");
    }

    /// <summary>Round robin with a time quantum and a cost for switching between different jobs.</summary>
    public static IReadOnlyList<Slice> RoundRobin(IReadOnlyList<Job> jobs, int quantum, int switchCost = 0)
    {
        throw new NotImplementedException("todo write RoundRobin()");
    }

    /// <summary>Turnaround, waiting and response time of every job in a timeline.</summary>
    public static Metrics Measure(IReadOnlyList<Job> jobs, IReadOnlyList<Slice> timeline)
    {
        throw new NotImplementedException("todo write Measure()");
    }
}
