namespace Dojo;

/// <summary>Fixed partitions assigned to nodes, rebalanced with as few moves as possible.</summary>
public sealed class PartitionMap
{
    private readonly string[] owner;
    private readonly SortedDictionary<string, SortedSet<int>> owned = new(StringComparer.Ordinal);

    public PartitionMap(int partitions)
    {
        ArgumentOutOfRangeException.ThrowIfLessThan(partitions, 1);
        owner = new string[partitions];
    }

    /// <summary>The partition of a key: it never changes.</summary>
    public int PartitionFor(string key)
    {
        return (int)(Hashing.Hash64(key) % (ulong)owner.Length);
    }

    /// <summary>Adds a node and returns the partitions moved to it.</summary>
    public IReadOnlyList<Move> AddNode(string node)
    {
        if (owned.ContainsKey(node))
        {
            throw new ArgumentException($"{node} is already in the cluster");
        }
        if (owned.Count == 0)
        {
            owned[node] = [.. Enumerable.Range(0, owner.Length)];
            Array.Fill(owner, node);
            return [];
        }
        var moves = new List<Move>();
        var share = owner.Length / (owned.Count + 1);
        for (var i = 0; i < share; i++)
        {
            var (donor, partitions) = owned.MaxBy(entry => entry.Value.Count);
            moves.Add(new Move(partitions.Max, donor, node));
            partitions.Remove(partitions.Max);
        }
        owned[node] = [];
        moves.ForEach(Give);
        return moves;
    }

    /// <summary>Removes a node and returns where its partitions went.</summary>
    public IReadOnlyList<Move> RemoveNode(string node)
    {
        if (!owned.TryGetValue(node, out var leaving))
        {
            throw new ArgumentException($"{node} is not in the cluster");
        }
        if (owned.Count == 1)
        {
            throw new InvalidOperationException("cannot remove the last node");
        }
        owned.Remove(node);
        var moves = new List<Move>();
        foreach (var partition in leaving) // ascending
        {
            var receiver = owned.MinBy(entry => entry.Value.Count).Key; // the first name on ties
            var move = new Move(partition, node, receiver);
            Give(move);
            moves.Add(move);
        }
        return moves;
    }

    public string OwnerOf(int partition)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(partition);
        ArgumentOutOfRangeException.ThrowIfGreaterThanOrEqual(partition, owner.Length);
        return owned.Count > 0 ? owner[partition] : throw new InvalidOperationException("the cluster has no nodes");
    }

    public string NodeFor(string key)
    {
        return OwnerOf(PartitionFor(key));
    }

    /// <summary>Every node, sorted, with its partitions in ascending order.</summary>
    public IReadOnlyDictionary<string, IReadOnlyList<int>> Assignment()
    {
        var copy = new SortedDictionary<string, IReadOnlyList<int>>(StringComparer.Ordinal);
        foreach (var (node, partitions) in owned)
        {
            copy[node] = [.. partitions];
        }
        return copy;
    }

    private void Give(Move move)
    {
        owned[move.To].Add(move.Partition);
        owner[move.Partition] = move.To;
    }
}
