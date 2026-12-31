using System.Diagnostics.CodeAnalysis;

namespace Dojo;

/// <summary>A hash map with separate chaining, power-of-two buckets and a load factor of 0.75.</summary>
public sealed class ChainedHashMap<TKey, TValue>
    where TKey : notnull
{
    /// <summary>The number of keys.</summary>
    public int Count => throw new NotImplementedException("todo count");

    public int BucketCount => throw new NotImplementedException("todo bucket count");

    /// <summary>All keys, in any order.</summary>
    public IEnumerable<TKey> Keys => throw new NotImplementedException("todo keys");

    public bool ContainsKey(TKey key)
    {
        throw new NotImplementedException("todo contains key");
    }

    public bool TryGetValue(TKey key, [MaybeNullWhen(false)] out TValue value)
    {
        throw new NotImplementedException("todo try get value");
    }

    /// <summary>Returns true when it added the key, false when it replaced the value.</summary>
    public bool Set(TKey key, TValue value)
    {
        throw new NotImplementedException("todo set");
    }

    /// <summary>Removes the key and gives the value it had.</summary>
    public bool Remove(TKey key, [MaybeNullWhen(false)] out TValue value)
    {
        throw new NotImplementedException("todo remove");
    }

    /// <summary>The number of entries in the longest bucket.</summary>
    public int LongestChain()
    {
        throw new NotImplementedException("todo longest chain");
    }
}
