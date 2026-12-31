namespace Dojo;

/// <summary>Places keys on a ring of shards with replicas, health tracking and a Bloom filter per shard.</summary>
public sealed class ShardedClient
{
    public ShardedClient(IReadOnlyDictionary<string, IShard> shards, int virtualNodes, int replicas, int failureThreshold)
    {
        throw new NotImplementedException("todo client");
    }

    /// <summary>The names of the healthy shards, sorted.</summary>
    public IReadOnlyList<string> Healthy => throw new NotImplementedException("todo healthy");

    /// <summary>Reads not sent to a shard because its Bloom filter ruled the key out.</summary>
    public long SkippedByFilter => throw new NotImplementedException("todo skipped");

    /// <summary>Writes to the healthy replicas; returns how many acknowledged.</summary>
    public int Put(string key, string value)
    {
        throw new NotImplementedException("todo put");
    }

    /// <summary>The first value found on a healthy replica that may hold the key.</summary>
    public string? Get(string key)
    {
        throw new NotImplementedException("todo get");
    }

    /// <summary>Pings the shards that are down and brings back those that answer.</summary>
    public void Probe()
    {
        throw new NotImplementedException("todo probe");
    }
}
