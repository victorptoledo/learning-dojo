namespace Dojo;

/// <summary>A bounded work queue that sheds low-priority work and drops jobs past their deadline.</summary>
public sealed class LoadSheddingQueue
{
    public LoadSheddingQueue(int capacity, int sheddableLimit, TimeSpan maxWait, TimeProvider clock)
    {
        throw new NotImplementedException("todo queue");
    }

    /// <summary>Live jobs queued.</summary>
    public int Count => throw new NotImplementedException("todo count");

    public QueueStats Stats => throw new NotImplementedException("todo stats");

    /// <summary>True if the job was queued.</summary>
    public bool Offer(string job, Priority priority)
    {
        throw new NotImplementedException("todo offer");
    }

    /// <summary>The next live job: critical first, oldest first.</summary>
    public string? Poll()
    {
        throw new NotImplementedException("todo poll");
    }
}
