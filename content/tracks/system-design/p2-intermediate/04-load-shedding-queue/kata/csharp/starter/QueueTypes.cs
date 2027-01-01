namespace Dojo;

/// <summary>Critical work (checkout, login) is kept; sheddable work (prefetch, batch) goes first.</summary>
public enum Priority
{
    Critical,
    Sheddable,
}

/// <summary>Counters since the queue was created.</summary>
public readonly record struct QueueStats(long Accepted, long Rejected, long Shed, long Expired, long Served);
