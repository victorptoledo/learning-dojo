namespace Dojo;

/// <summary>A value with the version the coordinator gave it; higher versions are newer.</summary>
public sealed record Versioned(string Value, long Version);

/// <summary>Thrown by a replica that cannot be reached.</summary>
public class ReplicaDownException(string name) : Exception($"{name} is down");

/// <summary>Thrown when fewer replicas than the quorum answered.</summary>
public class QuorumNotReachedException(string message) : Exception(message);

/// <summary>One in-memory replica. It keeps the highest version it was sent for each key.</summary>
public sealed class Replica(string name)
{
    private readonly Dictionary<string, Versioned> data = [];

    public bool Up { get; set; } = true;

    public int Reads { get; private set; }

    public int Writes { get; private set; }

    public void Write(string key, Versioned versioned)
    {
        Check();
        Writes++;
        if (versioned.Version > (data.GetValueOrDefault(key)?.Version ?? 0))
        {
            data[key] = versioned;
        }
    }

    public Versioned? Read(string key)
    {
        Check();
        Reads++;
        return data.GetValueOrDefault(key);
    }

    /// <summary>What the replica holds, even while down (for tests and debugging).</summary>
    public Versioned? Stored(string key) => data.GetValueOrDefault(key);

    private void Check()
    {
        if (!Up)
        {
            throw new ReplicaDownException(name);
        }
    }
}
