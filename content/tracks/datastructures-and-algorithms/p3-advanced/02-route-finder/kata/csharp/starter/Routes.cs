namespace Dojo;

/// <summary>BFS on grids, Dijkstra on weighted graphs and Kruskal's minimum spanning tree.</summary>
public static class Routes
{
    /// <summary>The fewest steps from S to E, or -1.</summary>
    public static int GridDistance(string[] grid)
    {
        throw new NotImplementedException("todo grid distance");
    }

    /// <summary>The length of the shortest path from the source to every node, or -1.</summary>
    public static long[] ShortestDistances(int n, IReadOnlyCollection<Edge> edges, int source)
    {
        throw new NotImplementedException("todo shortest distances");
    }

    /// <summary>The nodes of one shortest path, or an empty list.</summary>
    public static List<int> ShortestPath(int n, IReadOnlyCollection<Edge> edges, int source, int target)
    {
        throw new NotImplementedException("todo shortest path");
    }

    /// <summary>The total weight of a minimum spanning tree, or -1.</summary>
    public static long MinimumSpanningTree(int n, IReadOnlyCollection<Edge> edges)
    {
        throw new NotImplementedException("todo minimum spanning tree");
    }
}
