namespace Dojo;

/// <summary>One write in a partition's replication log: positions are 1, 2, 3, ...</summary>
public sealed record LogEntry(int Epoch, int Position, string Key, string Value);

/// <summary>
/// A copy of one partition: its replication log and the data the log produces. The leader appends;
/// followers apply the leader's entries in order.
/// </summary>
public sealed class Node(string name)
{
    private readonly List<LogEntry> log = [];
    private readonly Dictionary<string, string> data = [];

    public string Name => name;

    public bool IsDown { get; private set; }

    /// <summary>How many reads this node has served.</summary>
    public int Reads { get; private set; }

    /// <summary>Position of the last entry in this node's log (0 when empty).</summary>
    public int Position => log.Count;

    /// <summary>Epoch of the last entry in this node's log (0 when empty).</summary>
    public int LastEpoch => log.Count == 0 ? 0 : log[^1].Epoch;

    /// <summary>As a leader: writes the next entry of the log, in the given epoch.</summary>
    public LogEntry Append(int epoch, string key, string value)
    {
        var entry = new LogEntry(epoch, Position + 1, key, value);
        Apply(entry);
        return entry;
    }

    /// <summary>As a follower: applies the leader's entry that comes right after this node's position.</summary>
    public void Apply(LogEntry entry)
    {
        CheckUp();
        if (entry.Position != Position + 1)
        {
            throw new InvalidOperationException($"{name} is at {Position} and cannot apply entry {entry.Position}");
        }
        log.Add(entry);
        data[entry.Key] = entry.Value;
    }

    /// <summary>Up to <paramref name="max"/> entries after a position, in order.</summary>
    public IReadOnlyList<LogEntry> EntriesAfter(int position, int max)
    {
        CheckUp();
        return [.. log.Skip(position).Take(max)];
    }

    public string? Get(string key)
    {
        CheckUp();
        Reads++;
        return data.GetValueOrDefault(key);
    }

    /// <summary>Drops every entry after a position and rebuilds the data; returns how many went.</summary>
    public int TruncateTo(int position)
    {
        CheckUp();
        var dropped = Math.Max(0, log.Count - position);
        log.RemoveRange(log.Count - dropped, dropped);
        data.Clear();
        foreach (var entry in log)
        {
            data[entry.Key] = entry.Value;
        }
        return dropped;
    }

    public void Crash() => IsDown = true;

    public void Restart() => IsDown = false;

    private void CheckUp()
    {
        if (IsDown)
        {
            throw new NodeDownException(name);
        }
    }
}
