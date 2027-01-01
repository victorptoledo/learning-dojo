namespace Dojo;

/// <summary>Answers questions about the events of the last windowMillis milliseconds in O(1).</summary>
public sealed class EventWindow
{
    private readonly long windowMillis;
    private readonly Queue<Event> events = [];
    private readonly LinkedList<Event> maxima = []; // decreasing latencies: the first is the maximum
    private readonly Dictionary<string, int> perUser = [];
    private long latencySum;

    public EventWindow(long windowMillis)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(windowMillis, 1);
        this.windowMillis = windowMillis;
    }

    /// <summary>The clock.</summary>
    public long Now { get; private set; }

    /// <summary>The events in the window.</summary>
    public int Count => events.Count;

    /// <summary>The users with at least one event in the window.</summary>
    public int DistinctUsers => perUser.Count;

    /// <summary>The largest latency in the window.</summary>
    public int? MaxLatency => maxima.First?.Value.Latency;

    /// <summary>The mean latency in the window.</summary>
    public double? AverageLatency => Count > 0 ? (double)latencySum / Count : null;

    /// <summary>The user's events in the window.</summary>
    public int CountFor(string user)
    {
        return perUser.GetValueOrDefault(user);
    }

    /// <summary>Moves the clock to the timestamp and adds an event.</summary>
    public void Record(long timestamp, string user, int latencyMs)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(user);
        ArgumentOutOfRangeException.ThrowIfNegative(latencyMs);
        AdvanceTo(timestamp);
        var added = new Event(timestamp, user, latencyMs);
        events.Enqueue(added);
        perUser[user] = CountFor(user) + 1;
        latencySum += latencyMs;
        while (maxima.Last is { } last && last.Value.Latency < latencyMs)
        {
            maxima.RemoveLast(); // smaller and older: it can never be the maximum again
        }
        maxima.AddLast(added);
    }

    /// <summary>Moves the clock forward and drops the events that left the window.</summary>
    public void AdvanceTo(long now)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(now, Now);
        Now = now;
        while (events.TryPeek(out var gone) && gone.Timestamp <= now - windowMillis)
        {
            events.Dequeue();
            latencySum -= gone.Latency;
            if (--perUser[gone.User] == 0)
            {
                perUser.Remove(gone.User);
            }
            if (ReferenceEquals(maxima.First!.Value, gone))
            {
                maxima.RemoveFirst();
            }
        }
    }

    private sealed record Event(long Timestamp, string User, int Latency);
}
