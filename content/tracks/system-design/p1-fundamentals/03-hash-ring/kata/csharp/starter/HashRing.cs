namespace Dojo;

/// <summary>A consistent hash ring with virtual nodes.</summary>
public sealed class HashRing
{
    public HashRing(int virtualNodes)
    {
        throw new NotImplementedException("todo ring");
    }

    /// <summary>The node names, sorted.</summary>
    public IReadOnlyList<string> Nodes => throw new NotImplementedException("todo nodes");

    /// <summary>Places the node at its virtual points. Adding it twice changes nothing.</summary>
    public void Add(string? node)
    {
        throw new NotImplementedException("todo add");
    }

    /// <summary>Removes the node's points; an unknown node is ignored.</summary>
    public void Remove(string node)
    {
        throw new NotImplementedException("todo remove");
    }

    /// <summary>The first node at or after the key's point, wrapping around.</summary>
    public string NodeFor(string key)
    {
        throw new NotImplementedException("todo node for a key");
    }

    /// <summary>The owner and the next distinct nodes clockwise: the replicas of the key.</summary>
    public IReadOnlyList<string> NodesFor(string key, int count)
    {
        throw new NotImplementedException("todo replicas of a key");
    }
}
