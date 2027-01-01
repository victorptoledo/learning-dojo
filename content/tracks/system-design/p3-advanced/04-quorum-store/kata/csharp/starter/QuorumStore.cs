namespace Dojo;

/// <summary>The coordinator of a leaderless store with N replicas, write quorum W and read quorum R.</summary>
public sealed class QuorumStore
{
    public QuorumStore(IReadOnlyList<Replica> replicas, int w, int r)
    {
        throw new NotImplementedException("todo store");
    }

    /// <summary>True when every read quorum overlaps every write quorum (W + R > N).</summary>
    public bool Overlapping => throw new NotImplementedException("todo overlapping");

    /// <summary>Repair writes sent by reads so far.</summary>
    public long ReadRepairs => throw new NotImplementedException("todo read repairs");

    /// <summary>Writes to every reachable replica; fails with fewer than W acknowledgements.</summary>
    public long Put(string key, string value)
    {
        throw new NotImplementedException("todo put");
    }

    /// <summary>Reads R replicas, returns the newest value and repairs the stale ones.</summary>
    public string? Get(string key)
    {
        throw new NotImplementedException("todo get");
    }
}
