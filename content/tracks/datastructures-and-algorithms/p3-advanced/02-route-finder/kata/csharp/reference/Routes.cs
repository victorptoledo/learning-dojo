namespace Dojo;

/// <summary>BFS on grids, Dijkstra on weighted graphs and Kruskal's minimum spanning tree.</summary>
public static class Routes
{
    /// <summary>The fewest steps from S to E, or -1.</summary>
    public static int GridDistance(string[] grid)
    {
        var (start, end) = (FindCell(grid, 'S'), FindCell(grid, 'E'));
        var seen = grid.Select(row => new bool[row.Length]).ToArray();
        seen[start.Row][start.Column] = true;
        var queue = new Queue<(int Row, int Column, int Steps)>();
        queue.Enqueue((start.Row, start.Column, 0));
        while (queue.TryDequeue(out var cell))
        {
            var (row, column, steps) = cell;
            if ((row, column) == end)
            {
                return steps;
            }
            Visit(row + 1, column);
            Visit(row - 1, column);
            Visit(row, column + 1);
            Visit(row, column - 1);

            void Visit(int r, int c)
            {
                if (r < 0 || r >= grid.Length || c < 0 || c >= grid[r].Length || seen[r][c] || grid[r][c] == '#')
                {
                    return;
                }
                seen[r][c] = true;
                queue.Enqueue((r, c, steps + 1));
            }
        }
        return -1;
    }

    /// <summary>The length of the shortest path from the source to every node, or -1.</summary>
    public static long[] ShortestDistances(int n, IReadOnlyCollection<Edge> edges, int source)
    {
        var (distance, _) = Dijkstra(n, edges, source);
        return [.. distance.Select(d => d == long.MaxValue ? -1 : d)];
    }

    /// <summary>The nodes of one shortest path, or an empty list.</summary>
    public static List<int> ShortestPath(int n, IReadOnlyCollection<Edge> edges, int source, int target)
    {
        var (distance, previous) = Dijkstra(n, edges, source);
        var path = new List<int>();
        if (distance[target] == long.MaxValue)
        {
            return path;
        }
        for (var node = target; node != -1; node = previous[node])
        {
            path.Add(node);
        }
        path.Reverse();
        return path;
    }

    /// <summary>The total weight of a minimum spanning tree, or -1.</summary>
    public static long MinimumSpanningTree(int n, IReadOnlyCollection<Edge> edges)
    {
        CheckWeights(edges);
        var sets = new UnionFind(n);
        var total = 0L;
        foreach (var edge in edges.OrderBy(edge => edge.Weight))
        {
            if (sets.Union(edge.From, edge.To))
            {
                total += edge.Weight;
            }
        }
        return sets.Components <= 1 ? total : -1;
    }

    private static (int Row, int Column) FindCell(string[] grid, char wanted)
    {
        for (var row = 0; row < grid.Length; row++)
        {
            if (grid[row].IndexOf(wanted) is var column and >= 0)
            {
                return (row, column);
            }
        }
        throw new ArgumentException($"the grid needs an {wanted}");
    }

    private static void CheckWeights(IEnumerable<Edge> edges)
    {
        if (edges.Any(edge => edge.Weight < 0))
        {
            throw new ArgumentException("a weight cannot be negative");
        }
    }

    private static (long[] Distance, int[] Previous) Dijkstra(
        int n, IReadOnlyCollection<Edge> edges, int source)
    {
        CheckWeights(edges);
        var graph = edges.ToLookup(edge => edge.From);
        var distance = new long[n];
        var previous = new int[n];
        Array.Fill(distance, long.MaxValue);
        Array.Fill(previous, -1);
        distance[source] = 0;
        var queue = new PriorityQueue<int, long>();
        queue.Enqueue(source, 0);
        while (queue.TryDequeue(out var node, out var soFar))
        {
            if (soFar > distance[node])
            {
                continue; // an outdated entry: a shorter path was found
            }
            foreach (var edge in graph[node])
            {
                var candidate = soFar + edge.Weight;
                if (candidate < distance[edge.To])
                {
                    distance[edge.To] = candidate;
                    previous[edge.To] = node;
                    queue.Enqueue(edge.To, candidate);
                }
            }
        }
        return (distance, previous);
    }
}
