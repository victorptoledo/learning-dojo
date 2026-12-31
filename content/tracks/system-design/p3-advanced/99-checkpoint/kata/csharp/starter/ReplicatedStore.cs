namespace Dojo;

/// <summary>A partitioned key-value store with asynchronous followers and session guarantees.</summary>
public sealed class ReplicatedStore
{
    public ReplicatedStore(IReadOnlyList<IReadOnlyList<Node>> partitions)
    {
        throw new NotImplementedException("todo store");
    }

    /// <summary>How many lost entries Replicate has dropped from the nodes.</summary>
    public int TruncatedEntries => throw new NotImplementedException("todo truncated entries");

    public int PartitionFor(string key)
    {
        throw new NotImplementedException("todo partition for a key");
    }

    public string LeaderOf(int partition)
    {
        throw new NotImplementedException("todo leader of a partition");
    }

    public int EpochOf(int partition)
    {
        throw new NotImplementedException("todo epoch of a partition");
    }

    /// <summary>Appends on the leader and returns the position.</summary>
    public int Put(Session session, string key, string value)
    {
        throw new NotImplementedException("todo put");
    }

    /// <summary>Reads from the first follower that keeps the session's guarantees, or from the leader.</summary>
    public string? Get(Session session, string key)
    {
        throw new NotImplementedException("todo get");
    }

    /// <summary>Ships up to <paramref name="maxEntries"/> to each follower; returns how many in total.</summary>
    public int Replicate(int maxEntries)
    {
        throw new NotImplementedException("todo replicate");
    }

    /// <summary>How far a node is behind its leader.</summary>
    public int Lag(string node)
    {
        throw new NotImplementedException("todo lag");
    }

    /// <summary>Promotes the most advanced follower of a partition whose leader is down.</summary>
    public Failover Failover(int partition)
    {
        throw new NotImplementedException("todo failover");
    }
}
