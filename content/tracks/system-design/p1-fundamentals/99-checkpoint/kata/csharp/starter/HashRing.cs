namespace Dojo;

/// <summary>A consistent hash ring with virtual nodes (the Hash Ring kata, solved).</summary>
public sealed class HashRing
{
    private readonly int virtualNodes;
    private readonly SortedList<ulong, string> points = [];
    private readonly HashSet<string> nodes = [];

    public HashRing(int virtualNodes)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(virtualNodes, 1);
        this.virtualNodes = virtualNodes;
    }

    public void Add(string node)
    {
        if (nodes.Add(node))
        {
            for (var i = 0; i < virtualNodes; i++)
            {
                points[Hashing.Hash64($"{node}#{i}")] = node;
            }
        }
    }

    /// <summary>The owner and the next distinct nodes clockwise.</summary>
    public IReadOnlyList<string> NodesFor(string key, int count)
    {
        var hash = Hashing.Hash64(key);
        var after = points.SkipWhile(point => point.Key < hash);
        var before = points.TakeWhile(point => point.Key < hash);
        return [.. after.Concat(before).Select(point => point.Value).Distinct().Take(count)];
    }
}
