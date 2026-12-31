namespace Dojo;

/// <summary>A consistent hash ring with virtual nodes.</summary>
public sealed class HashRing
{
    private readonly int virtualNodes;
    private readonly SortedList<ulong, string> points = [];
    private readonly SortedSet<string> nodes = new(StringComparer.Ordinal);

    public HashRing(int virtualNodes)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(virtualNodes, 1);
        this.virtualNodes = virtualNodes;
    }

    /// <summary>The node names, sorted.</summary>
    public IReadOnlyList<string> Nodes => [.. nodes];

    /// <summary>Places the node at its virtual points. Adding it twice changes nothing.</summary>
    public void Add(string? node)
    {
        ArgumentException.ThrowIfNullOrWhiteSpace(node);
        if (!nodes.Add(node))
        {
            return;
        }
        for (var i = 0; i < virtualNodes; i++)
        {
            points[Hashing.Hash64($"{node}#{i}")] = node;
        }
    }

    /// <summary>Removes the node's points; an unknown node is ignored.</summary>
    public void Remove(string node)
    {
        if (!nodes.Remove(node))
        {
            return;
        }
        for (var i = 0; i < virtualNodes; i++)
        {
            points.Remove(Hashing.Hash64($"{node}#{i}"));
        }
    }

    /// <summary>The first node at or after the key's point, wrapping around.</summary>
    public string NodeFor(string key)
    {
        if (points.Count == 0)
        {
            throw new InvalidOperationException("the ring has no nodes");
        }
        return points.Values[Start(key)];
    }

    /// <summary>The owner and the next distinct nodes clockwise: the replicas of the key.</summary>
    public IReadOnlyList<string> NodesFor(string key, int count)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(count);
        var wanted = Math.Min(count, nodes.Count);
        var found = new List<string>(wanted);
        var start = Start(key);
        for (var step = 0; found.Count < wanted; step++)
        {
            var node = points.Values[(start + step) % points.Count];
            if (!found.Contains(node))
            {
                found.Add(node);
            }
        }
        return found;
    }

    /// <summary>The index of the first point at or after the key's, or 0 past the end.</summary>
    private int Start(string key)
    {
        var hash = Hashing.Hash64(key);
        var (low, high) = (0, points.Count);
        while (low < high)
        {
            var middle = (low + high) / 2;
            if (points.Keys[middle] < hash)
            {
                low = middle + 1;
            }
            else
            {
                high = middle;
            }
        }
        return low < points.Count ? low : 0;
    }
}
