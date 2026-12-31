namespace Dojo;

/// <summary>Disjoint sets with path compression and union by size.</summary>
public sealed class UnionFind
{
    public UnionFind(int n)
    {
        throw new NotImplementedException("todo union find");
    }

    /// <summary>The number of sets.</summary>
    public int Components => throw new NotImplementedException("todo components");

    /// <summary>The representative of the set of x.</summary>
    public int Find(int x)
    {
        throw new NotImplementedException("todo find");
    }

    /// <summary>Merges two sets; false when they were one already.</summary>
    public bool Union(int a, int b)
    {
        throw new NotImplementedException("todo union");
    }

    public bool Connected(int a, int b)
    {
        throw new NotImplementedException("todo connected");
    }

    /// <summary>The number of elements in the set of x.</summary>
    public int Size(int x)
    {
        throw new NotImplementedException("todo size");
    }
}
