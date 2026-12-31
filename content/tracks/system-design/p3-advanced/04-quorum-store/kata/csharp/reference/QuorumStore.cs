namespace Dojo;

/// <summary>The coordinator of a leaderless store with N replicas, write quorum W and read quorum R.</summary>
public sealed class QuorumStore
{
    private readonly IReadOnlyList<Replica> replicas;
    private readonly int w;
    private readonly int r;
    private long lastVersion;

    public QuorumStore(IReadOnlyList<Replica> replicas, int w, int r)
    {
        if (w < 1 || w > replicas.Count || r < 1 || r > replicas.Count)
        {
            throw new ArgumentException("need N >= 1 and 1 <= W, R <= N");
        }
        this.replicas = [.. replicas];
        this.w = w;
        this.r = r;
    }

    /// <summary>True when every read quorum overlaps every write quorum (W + R > N).</summary>
    public bool Overlapping => w + r > replicas.Count;

    /// <summary>Repair writes sent by reads so far.</summary>
    public long ReadRepairs { get; private set; }

    /// <summary>Writes to every reachable replica; fails with fewer than W acknowledgements.</summary>
    public long Put(string key, string value)
    {
        var versioned = new Versioned(value, ++lastVersion);
        var acks = replicas.Count(replica => TryWrite(replica, key, versioned));
        return acks >= w
            ? versioned.Version
            : throw new QuorumNotReachedException($"write of {key}: {acks} of {w} acknowledgements");
    }

    /// <summary>Reads R replicas, returns the newest value and repairs the stale ones.</summary>
    public string? Get(string key)
    {
        var answers = new List<(Replica Replica, Versioned? Versioned)>();
        foreach (var replica in replicas)
        {
            if (answers.Count == r)
            {
                break;
            }
            try
            {
                answers.Add((replica, replica.Read(key)));
            }
            catch (ReplicaDownException)
            {
                // try the next replica
            }
        }
        if (answers.Count < r)
        {
            throw new QuorumNotReachedException($"read of {key}: {answers.Count} of {r} answers");
        }
        var newest = answers.MaxBy(answer => answer.Versioned?.Version ?? 0).Versioned;
        if (newest is null)
        {
            return null;
        }
        var stale = answers.Where(answer => (answer.Versioned?.Version ?? 0) < newest.Version);
        ReadRepairs += stale.Count(answer => TryWrite(answer.Replica, key, newest));
        return newest.Value;
    }

    /// <summary>False when the replica is down: it simply does not acknowledge.</summary>
    private static bool TryWrite(Replica replica, string key, Versioned versioned)
    {
        try
        {
            replica.Write(key, versioned);
            return true;
        }
        catch (ReplicaDownException)
        {
            return false;
        }
    }
}
