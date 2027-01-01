using System.Diagnostics.CodeAnalysis;

namespace Dojo;

/// <summary>A bounded, thread-safe cache with LRU eviction and a time to live per entry.</summary>
public sealed class LruTtlCache<TKey, TValue> where TKey : notnull
{
    private sealed record Entry(TKey Key, TValue Value, DateTimeOffset ExpiresAt);

    private readonly Lock gate = new();
    private readonly int capacity;
    private readonly TimeSpan defaultTtl;
    private readonly TimeProvider clock;
    private readonly LinkedList<Entry> order = new(); // least recently used first
    private readonly Dictionary<TKey, LinkedListNode<Entry>> nodes = [];
    private CacheStats stats;

    public LruTtlCache(int capacity, TimeSpan defaultTtl, TimeProvider clock)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(capacity, 1);
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(defaultTtl, TimeSpan.Zero);
        this.capacity = capacity;
        this.defaultTtl = defaultTtl;
        this.clock = clock;
    }

    /// <summary>Live entries (expired ones are removed first).</summary>
    public int Count
    {
        get
        {
            lock (gate)
            {
                RemoveExpired(clock.GetUtcNow());
                return nodes.Count;
            }
        }
    }

    public CacheStats Stats
    {
        get
        {
            lock (gate) return stats;
        }
    }

    public void Put(TKey key, TValue value) => Put(key, value, defaultTtl);

    public void Put(TKey key, TValue value, TimeSpan ttl)
    {
        ArgumentOutOfRangeException.ThrowIfLessThanOrEqual(ttl, TimeSpan.Zero);
        lock (gate)
        {
            var now = clock.GetUtcNow();
            if (nodes.TryGetValue(key, out var old))
            {
                order.Remove(old);
            }
            else if (nodes.Count >= capacity)
            {
                MakeRoom(now);
            }
            nodes[key] = order.AddLast(new Entry(key, value, now + ttl));
        }
    }

    public bool TryGet(TKey key, [MaybeNullWhen(false)] out TValue value)
    {
        lock (gate)
        {
            var found = Lookup(key, out value);
            stats = found ? stats with { Hits = stats.Hits + 1 } : stats with { Misses = stats.Misses + 1 };
            return found;
        }
    }

    /// <summary>The cached value, or the loader's result (loaded once, then cached).</summary>
    public TValue GetOrLoad(TKey key, Func<TKey, TValue> loader)
    {
        lock (gate) // held while loading: concurrent callers wait, then hit
        {
            if (TryGet(key, out var cached))
            {
                return cached;
            }
            var loaded = loader(key);
            Put(key, loaded);
            return loaded;
        }
    }

    /// <summary>Removes the key; true if a live entry was there.</summary>
    public bool Invalidate(TKey key)
    {
        lock (gate)
        {
            if (!nodes.TryGetValue(key, out var node))
            {
                return false;
            }
            Remove(node);
            return clock.GetUtcNow() < node.Value.ExpiresAt;
        }
    }

    private bool Lookup(TKey key, [MaybeNullWhen(false)] out TValue value)
    {
        value = default;
        if (!nodes.TryGetValue(key, out var node))
        {
            return false;
        }
        if (clock.GetUtcNow() >= node.Value.ExpiresAt)
        {
            Remove(node);
            stats = stats with { Expirations = stats.Expirations + 1 };
            return false;
        }
        order.Remove(node);
        order.AddLast(node); // now the most recently used
        value = node.Value.Value;
        return true;
    }

    private void MakeRoom(DateTimeOffset now)
    {
        RemoveExpired(now);
        if (nodes.Count >= capacity)
        {
            Remove(order.First!);
            stats = stats with { Evictions = stats.Evictions + 1 };
        }
    }

    private void RemoveExpired(DateTimeOffset now)
    {
        foreach (var node in nodes.Values.Where(node => now >= node.Value.ExpiresAt).ToList())
        {
            Remove(node);
            stats = stats with { Expirations = stats.Expirations + 1 };
        }
    }

    private void Remove(LinkedListNode<Entry> node)
    {
        order.Remove(node);
        nodes.Remove(node.Value.Key);
    }
}
