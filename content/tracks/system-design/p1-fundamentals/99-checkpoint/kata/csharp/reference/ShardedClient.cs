namespace Dojo;

/// <summary>Places keys on a ring of shards with replicas, health tracking and a Bloom filter per shard.</summary>
public sealed class ShardedClient
{
    private sealed class ShardState(IShard shard)
    {
        public IShard Shard { get; } = shard;
        public BloomFilter Filter { get; } = BloomFilter.ForCapacity(100_000, 0.01);
        public int Failures { get; set; }
        public bool Down { get; set; }
    }

    private readonly SortedDictionary<string, ShardState> states = new(StringComparer.Ordinal);
    private readonly HashRing ring;
    private readonly int replicas;
    private readonly int failureThreshold;

    public ShardedClient(IReadOnlyDictionary<string, IShard> shards, int virtualNodes, int replicas, int failureThreshold)
    {
        ArgumentOutOfRangeException.ThrowIfZero(shards.Count);
        ArgumentOutOfRangeException.ThrowIfLessThan(replicas, 1);
        ArgumentOutOfRangeException.ThrowIfLessThan(failureThreshold, 1);
        ring = new HashRing(virtualNodes);
        this.replicas = replicas;
        this.failureThreshold = failureThreshold;
        foreach (var (name, shard) in shards)
        {
            states.Add(name, new ShardState(shard));
            ring.Add(name);
        }
    }

    /// <summary>The names of the healthy shards, sorted.</summary>
    public IReadOnlyList<string> Healthy => [.. states.Where(entry => !entry.Value.Down).Select(entry => entry.Key)];

    /// <summary>Reads not sent to a shard because its Bloom filter ruled the key out.</summary>
    public long SkippedByFilter { get; private set; }

    /// <summary>Writes to the healthy replicas; returns how many acknowledged.</summary>
    public int Put(string key, string value)
    {
        var acks = 0;
        foreach (var state in HealthyReplicas(key))
        {
            try
            {
                state.Shard.Put(key, value);
                state.Failures = 0;
                state.Filter.Add(key);
                acks++;
            }
            catch (ShardUnavailableException)
            {
                Failed(state);
            }
        }
        return acks > 0 ? acks : throw new UnavailableException($"no replica of {key} accepted the write");
    }

    /// <summary>The first value found on a healthy replica that may hold the key.</summary>
    public string? Get(string key)
    {
        foreach (var state in HealthyReplicas(key))
        {
            if (!state.Filter.MightContain(key))
            {
                SkippedByFilter++;
                continue;
            }
            try
            {
                var value = state.Shard.Get(key);
                state.Failures = 0;
                if (value is not null)
                {
                    return value;
                }
            }
            catch (ShardUnavailableException)
            {
                Failed(state);
            }
        }
        return null;
    }

    /// <summary>Pings the shards that are down and brings back those that answer.</summary>
    public void Probe()
    {
        foreach (var state in states.Values.Where(state => state.Down && state.Shard.Ping()))
        {
            state.Down = false;
            state.Failures = 0;
        }
    }

    private List<ShardState> HealthyReplicas(string key) =>
        [.. ring.NodesFor(key, replicas).Select(name => states[name]).Where(state => !state.Down)];

    private void Failed(ShardState state)
    {
        state.Failures++;
        state.Down = state.Failures >= failureThreshold;
    }
}
