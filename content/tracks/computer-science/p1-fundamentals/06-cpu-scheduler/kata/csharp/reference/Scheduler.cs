namespace Dojo;

/// <summary>CPU scheduling policies on one core, and the metrics that compare them.</summary>
public static class Scheduler
{
    /// <summary>First come, first served: arrival order, each job to completion.</summary>
    public static IReadOnlyList<Slice> Fcfs(IReadOnlyList<Job> jobs)
    {
        return RunToCompletion(jobs, job => job.Arrival);
    }

    /// <summary>Non-preemptive shortest job first; ties by arrival, then input order.</summary>
    public static IReadOnlyList<Slice> Sjf(IReadOnlyList<Job> jobs)
    {
        return RunToCompletion(jobs, job => (job.Burst, job.Arrival));
    }

    /// <summary>Preemptive shortest remaining time first; ties by arrival, then input order.</summary>
    public static IReadOnlyList<Slice> Srtf(IReadOnlyList<Job> jobs)
    {
        Check(jobs);
        var remaining = jobs.ToDictionary(job => job, job => job.Burst);
        var timeline = new List<Slice>();
        var t = 0;
        while (jobs.Where(job => remaining[job] > 0).ToList() is { Count: > 0 } pending)
        {
            var nextArrival = pending.Select(job => job.Arrival).Where(arrival => arrival > t)
                .DefaultIfEmpty(int.MaxValue).Min();
            // MinBy returns the first of equal jobs, so they keep the input order
            var next = pending.Where(job => job.Arrival <= t).MinBy(job => (remaining[job], job.Arrival));
            if (next is null)
            {
                t = nextArrival;
                continue;
            }
            // run until it finishes or until somebody arrives: nothing can change before
            var until = Math.Min(t + remaining[next], nextArrival);
            Add(timeline, next, t, until);   // your append-and-merge helper
            remaining[next] -= until - t;
            t = until;
        }
        return timeline;
    }

    /// <summary>Round robin with a time quantum and a cost for switching between different jobs.</summary>
    public static IReadOnlyList<Slice> RoundRobin(IReadOnlyList<Job> jobs, int quantum, int switchCost = 0)
    {
        Check(jobs);
        ArgumentOutOfRangeException.ThrowIfNegativeOrZero(quantum);
        ArgumentOutOfRangeException.ThrowIfNegative(switchCost);
        var remaining = jobs.ToDictionary(job => job, job => job.Burst);
        var arriving = new Queue<Job>(jobs.OrderBy(job => job.Arrival));
        var queue = new Queue<Job>();
        var timeline = new List<Slice>();
        var t = 0;
        Job? last = null;
        Admit();
        while (queue.Count > 0 || arriving.Count > 0)
        {
            if (!queue.TryDequeue(out var job))
            {
                t = arriving.Peek().Arrival;
                last = null;   // the CPU was idle
                Admit();
                continue;
            }
            if (last is not null && last != job)
            {
                t += switchCost;
                Admit();
            }
            var run = Math.Min(quantum, remaining[job]);
            Add(timeline, job, t, t + run);
            t += run;
            remaining[job] -= run;
            Admit();
            if (remaining[job] > 0)
            {
                queue.Enqueue(job);
            }
            last = job;
        }
        return timeline;

        void Admit()
        {
            while (arriving.TryPeek(out var next) && next.Arrival <= t)
            {
                queue.Enqueue(arriving.Dequeue());
            }
        }
    }

    /// <summary>Turnaround, waiting and response time of every job in a timeline.</summary>
    public static Metrics Measure(IReadOnlyList<Job> jobs, IReadOnlyList<Slice> timeline)
    {
        var slices = timeline.ToLookup(slice => slice.Name);
        foreach (var job in jobs)
        {
            if (slices[job.Name].Sum(slice => slice.End - slice.Start) != job.Burst)
            {
                throw new ArgumentException($"the timeline does not run {job.Name} for its whole burst", nameof(timeline));
            }
        }
        var turnaround = jobs.ToDictionary(job => job.Name, job => slices[job.Name].Max(slice => slice.End) - job.Arrival);
        return new Metrics(
            turnaround,
            jobs.ToDictionary(job => job.Name, job => turnaround[job.Name] - job.Burst),
            jobs.ToDictionary(job => job.Name, job => slices[job.Name].Min(slice => slice.Start) - job.Arrival));
    }

    /// <summary>Whenever the CPU is free, the ready job with the smallest key runs to completion.</summary>
    private static List<Slice> RunToCompletion<TKey>(IReadOnlyList<Job> jobs, Func<Job, TKey> key)
    {
        Check(jobs);
        var pending = jobs.ToList();
        var timeline = new List<Slice>();
        var t = 0;
        while (pending.Count > 0)
        {
            t = Math.Max(t, pending.Min(job => job.Arrival));
            var next = pending.Where(job => job.Arrival <= t).MinBy(key)!;
            pending.Remove(next);
            Add(timeline, next, t, t + next.Burst);
            t += next.Burst;
        }
        return timeline;
    }

    /// <summary>Appends a slice, merging it with the previous one when the same job just continues.</summary>
    private static void Add(List<Slice> timeline, Job job, int start, int end)
    {
        if (timeline is [.., var last] && last.Name == job.Name && last.End == start)
        {
            timeline[^1] = last with { End = end };
        }
        else
        {
            timeline.Add(new Slice(job.Name, start, end));
        }
    }

    private static void Check(IReadOnlyList<Job> jobs)
    {
        if (jobs.Count == 0)
        {
            throw new ArgumentException("no jobs", nameof(jobs));
        }
        if (jobs.DistinctBy(job => job.Name).Count() < jobs.Count)
        {
            throw new ArgumentException("job names must be unique", nameof(jobs));
        }
        if (jobs.FirstOrDefault(job => job.Arrival < 0 || job.Burst <= 0) is { } invalid)
        {
            throw new ArgumentException($"invalid {invalid}", nameof(jobs));
        }
    }
}
