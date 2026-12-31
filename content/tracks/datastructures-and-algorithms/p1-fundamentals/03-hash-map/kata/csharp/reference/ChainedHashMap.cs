using System.Diagnostics.CodeAnalysis;

namespace Dojo;

/// <summary>A hash map with separate chaining, power-of-two buckets and a load factor of 0.75.</summary>
public sealed class ChainedHashMap<TKey, TValue>
    where TKey : notnull
{
    private const int InitialBuckets = 16;

    private Entry?[] buckets = new Entry?[InitialBuckets];

    /// <summary>The number of keys.</summary>
    public int Count { get; private set; }

    public int BucketCount => buckets.Length;

    /// <summary>All keys, in any order.</summary>
    public IEnumerable<TKey> Keys
    {
        get
        {
            foreach (var head in buckets)
            {
                for (var entry = head; entry is not null; entry = entry.Next)
                {
                    yield return entry.Key;
                }
            }
        }
    }

    public bool ContainsKey(TKey key)
    {
        return Find(key) is not null;
    }

    public bool TryGetValue(TKey key, [MaybeNullWhen(false)] out TValue value)
    {
        var entry = Find(key);
        value = entry is null ? default : entry.Value;
        return entry is not null;
    }

    /// <summary>Returns true when it added the key, false when it replaced the value.</summary>
    public bool Set(TKey key, TValue value)
    {
        if (Find(key) is { } existing)
        {
            existing.Value = value;
            return false;
        }
        ref var head = ref buckets[IndexOf(key)];
        head = new Entry(key, value) { Next = head };
        Count++;
        if (Count > buckets.Length * 0.75)
        {
            Grow();
        }
        return true;
    }

    /// <summary>Removes the key and gives the value it had.</summary>
    public bool Remove(TKey key, [MaybeNullWhen(false)] out TValue value)
    {
        ArgumentNullException.ThrowIfNull(key);
        ref var link = ref buckets[IndexOf(key)];
        while (link is not null && !link.Key.Equals(key))
        {
            link = ref link.Next;
        }
        if (link is null)
        {
            value = default;
            return false;
        }
        value = link.Value;
        link = link.Next;
        Count--;
        return true;
    }

    /// <summary>The number of entries in the longest bucket.</summary>
    public int LongestChain()
    {
        var longest = 0;
        foreach (var head in buckets)
        {
            var length = 0;
            for (var entry = head; entry is not null; entry = entry.Next)
            {
                length++;
            }
            longest = Math.Max(longest, length);
        }
        return longest;
    }

    private int IndexOf(TKey key)
    {
        var h = key.GetHashCode();
        return (h ^ (h >>> 16)) & (buckets.Length - 1);
    }

    private Entry? Find(TKey key)
    {
        ArgumentNullException.ThrowIfNull(key);
        var entry = buckets[IndexOf(key)];
        while (entry is not null && !entry.Key.Equals(key))
        {
            entry = entry.Next;
        }
        return entry;
    }

    private void Grow()
    {
        var old = buckets;
        buckets = new Entry?[old.Length * 2];
        foreach (var head in old)
        {
            var entry = head;
            while (entry is not null)
            {
                var next = entry.Next;
                ref var target = ref buckets[IndexOf(entry.Key)];
                entry.Next = target;
                target = entry;
                entry = next;
            }
        }
    }

    private sealed class Entry(TKey key, TValue value)
    {
        public readonly TKey Key = key;
        public TValue Value = value;
        public Entry? Next;
    }
}
