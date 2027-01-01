namespace Dojo;

/// <summary>Disjoint sets with path compression and union by size.</summary>
public sealed class UnionFind
{
    private readonly int[] parent;
    private readonly int[] sizes;

    public UnionFind(int n)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(n);
        parent = [.. Enumerable.Range(0, n)];
        sizes = [.. Enumerable.Repeat(1, n)];
        Components = n;
    }

    /// <summary>The number of sets.</summary>
    public int Components { get; private set; }

    /// <summary>The representative of the set of x.</summary>
    public int Find(int x)
    {
        var root = x;
        while (parent[root] != root)
        {
            root = parent[root];
        }
        while (parent[x] != root) // second pass: point the whole path at the root
        {
            (parent[x], x) = (root, parent[x]);
        }
        return root;
    }

    /// <summary>Merges two sets; false when they were one already.</summary>
    public bool Union(int a, int b)
    {
        var (large, small) = (Find(a), Find(b));
        if (large == small)
        {
            return false;
        }
        if (sizes[large] < sizes[small])
        {
            (large, small) = (small, large);
        }
        parent[small] = large;
        sizes[large] += sizes[small];
        Components--;
        return true;
    }

    public bool Connected(int a, int b)
    {
        return Find(a) == Find(b);
    }

    /// <summary>The number of elements in the set of x.</summary>
    public int Size(int x)
    {
        return sizes[Find(x)];
    }
}
