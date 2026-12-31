using System.Diagnostics.CodeAnalysis;

namespace Dojo;

/// <summary>A bounded, thread-safe cache with LRU eviction and a time to live per entry.</summary>
public sealed class LruTtlCache<TKey, TValue> where TKey : notnull
{
    public LruTtlCache(int capacity, TimeSpan defaultTtl, TimeProvider clock)
    {
        throw new NotImplementedException("todo cache");
    }

    /// <summary>Live entries (expired ones are removed first).</summary>
    public int Count => throw new NotImplementedException("todo count");

    public CacheStats Stats => throw new NotImplementedException("todo stats");

    public void Put(TKey key, TValue value) => throw new NotImplementedException("todo put");

    public void Put(TKey key, TValue value, TimeSpan ttl)
    {
        throw new NotImplementedException("todo put with a TTL");
    }

    public bool TryGet(TKey key, [MaybeNullWhen(false)] out TValue value)
    {
        throw new NotImplementedException("todo get");
    }

    /// <summary>The cached value, or the loader's result (loaded once, then cached).</summary>
    public TValue GetOrLoad(TKey key, Func<TKey, TValue> loader)
    {
        throw new NotImplementedException("todo get or load");
    }

    /// <summary>Removes the key; true if a live entry was there.</summary>
    public bool Invalidate(TKey key)
    {
        throw new NotImplementedException("todo invalidate");
    }
}
