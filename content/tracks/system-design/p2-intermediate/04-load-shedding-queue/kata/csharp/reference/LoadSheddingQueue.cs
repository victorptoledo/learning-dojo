namespace Dojo;

/// <summary>A bounded work queue that sheds low-priority work and drops jobs past their deadline.</summary>
public sealed class LoadSheddingQueue
{
    private readonly record struct Job(string Id, DateTimeOffset OfferedAt);

    private readonly Lock gate = new();
    private readonly int capacity;
    private readonly int sheddableLimit;
    private readonly TimeSpan maxWait;
    private readonly TimeProvider clock;
    private readonly LinkedList<Job> critical = new();
    private readonly LinkedList<Job> sheddable = new();
    private QueueStats stats;

    public LoadSheddingQueue(int capacity, int sheddableLimit, TimeSpan maxWait, TimeProvider clock)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(capacity, 1);
        ArgumentOutOfRangeException.ThrowIfNegative(sheddableLimit);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(sheddableLimit, capacity);
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(maxWait, TimeSpan.Zero);
        this.capacity = capacity;
        this.sheddableLimit = sheddableLimit;
        this.maxWait = maxWait;
        this.clock = clock;
    }

    /// <summary>Live jobs queued.</summary>
    public int Count
    {
        get
        {
            lock (gate)
            {
                DropExpired(clock.GetUtcNow());
                return critical.Count + sheddable.Count;
            }
        }
    }

    public QueueStats Stats
    {
        get
        {
            lock (gate) return stats;
        }
    }

    /// <summary>True if the job was queued.</summary>
    public bool Offer(string job, Priority priority)
    {
        lock (gate)
        {
            var now = clock.GetUtcNow();
            DropExpired(now);
            if (priority == Priority.Critical && critical.Count + sheddable.Count >= capacity && sheddable.Count > 0)
            {
                sheddable.RemoveLast(); // the newest one makes room
                stats = stats with { Shed = stats.Shed + 1 };
            }
            var limit = priority == Priority.Critical ? capacity : sheddableLimit;
            if (critical.Count + sheddable.Count >= limit)
            {
                stats = stats with { Rejected = stats.Rejected + 1 };
                return false;
            }
            (priority == Priority.Critical ? critical : sheddable).AddLast(new Job(job, now));
            stats = stats with { Accepted = stats.Accepted + 1 };
            return true;
        }
    }

    /// <summary>The next live job: critical first, oldest first.</summary>
    public string? Poll()
    {
        lock (gate)
        {
            DropExpired(clock.GetUtcNow());
            var queue = critical.Count > 0 ? critical : sheddable;
            if (queue.First is not { } next)
            {
                return null;
            }
            queue.RemoveFirst();
            stats = stats with { Served = stats.Served + 1 };
            return next.Value.Id;
        }
    }

    private void DropExpired(DateTimeOffset now)
    {
        foreach (var queue in new[] { critical, sheddable })
        {
            while (queue.First is { } oldest && now - oldest.Value.OfferedAt >= maxWait)
            {
                queue.RemoveFirst();
                stats = stats with { Expired = stats.Expired + 1 };
            }
        }
    }
}
