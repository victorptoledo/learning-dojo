namespace Dojo;

/// <summary>Answers questions about the events of the last windowMillis milliseconds in O(1).</summary>
public sealed class EventWindow
{
    public EventWindow(long windowMillis)
    {
        throw new NotImplementedException("todo event window");
    }

    /// <summary>The clock.</summary>
    public long Now => throw new NotImplementedException("todo now");

    /// <summary>The events in the window.</summary>
    public int Count => throw new NotImplementedException("todo count");

    /// <summary>The users with at least one event in the window.</summary>
    public int DistinctUsers => throw new NotImplementedException("todo distinct users");

    /// <summary>The largest latency in the window.</summary>
    public int? MaxLatency => throw new NotImplementedException("todo max latency");

    /// <summary>The mean latency in the window.</summary>
    public double? AverageLatency => throw new NotImplementedException("todo average latency");

    /// <summary>The user's events in the window.</summary>
    public int CountFor(string user)
    {
        throw new NotImplementedException("todo count for a user");
    }

    /// <summary>Moves the clock to the timestamp and adds an event.</summary>
    public void Record(long timestamp, string user, int latencyMs)
    {
        throw new NotImplementedException("todo record");
    }

    /// <summary>Moves the clock forward and drops the events that left the window.</summary>
    public void AdvanceTo(long now)
    {
        throw new NotImplementedException("todo advance to");
    }
}
