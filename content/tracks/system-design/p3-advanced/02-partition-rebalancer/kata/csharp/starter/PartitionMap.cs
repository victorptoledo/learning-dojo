namespace Dojo;

/// <summary>Fixed partitions assigned to nodes, rebalanced with as few moves as possible.</summary>
public sealed class PartitionMap
{
    public PartitionMap(int partitions)
    {
        throw new NotImplementedException("todo partition map");
    }

    /// <summary>The partition of a key: it never changes.</summary>
    public int PartitionFor(string key)
    {
        throw new NotImplementedException("todo partition for a key");
    }

    /// <summary>Adds a node and returns the partitions moved to it.</summary>
    public IReadOnlyList<Move> AddNode(string node)
    {
        throw new NotImplementedException("todo add node");
    }

    /// <summary>Removes a node and returns where its partitions went.</summary>
    public IReadOnlyList<Move> RemoveNode(string node)
    {
        throw new NotImplementedException("todo remove node");
    }

    public string OwnerOf(int partition)
    {
        throw new NotImplementedException("todo owner of a partition");
    }

    public string NodeFor(string key)
    {
        throw new NotImplementedException("todo node for a key");
    }

    /// <summary>Every node, sorted, with its partitions in ascending order.</summary>
    public IReadOnlyDictionary<string, IReadOnlyList<int>> Assignment()
    {
        throw new NotImplementedException("todo assignment");
    }
}
