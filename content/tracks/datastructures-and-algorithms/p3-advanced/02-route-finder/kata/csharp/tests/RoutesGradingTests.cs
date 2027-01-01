using Xunit;

namespace Dojo.Tests;

public class RoutesGradingTests
{
    private const double Seconds = 5;

    private static Edge[] RandomEdges(Random random, int n, int count, int maxWeight) =>
        [.. Enumerable.Range(0, count).Select(_ => new Edge(random.Next(n), random.Next(n), random.Next(maxWeight + 1)))];

    // ---- union-find ----

    [Fact]
    public void Union_find_matches_naive_labels()
    {
        const int N = 60;
        var random = new Random(41);
        var sets = new UnionFind(N);
        int[] label = [.. Enumerable.Range(0, N)];
        for (var step = 0; step < 2_000; step++)
        {
            var (a, b, c, d) = (random.Next(N), random.Next(N), random.Next(N), random.Next(N));
            Assert.Equal(label[a] != label[b], sets.Union(a, b));
            var (from, to) = (label[b], label[a]);
            label = [.. label.Select(name => name == from ? to : name)];
            Assert.Equal(label[c] == label[d], sets.Connected(c, d));
            Assert.Equal(label.Count(name => name == label[c]), sets.Size(c));
            Assert.Equal(label.Distinct().Count(), sets.Components);
        }
        Assert.Throws<IndexOutOfRangeException>(() => sets.Find(N));
        Assert.Throws<IndexOutOfRangeException>(() => sets.Find(-1));
    }

    [Fact]
    public void Union_find_stays_fast_on_a_chain() => Limit.Within(Seconds, () =>
    {
        const int N = 1_000_000;
        var sets = new UnionFind(N);
        for (var i = 0; i + 1 < N; i++)
        {
            sets.Union(i, i + 1);
        }
        Assert.Equal(1, sets.Components);
        Assert.Equal(N, sets.Size(0));
        Assert.True(Enumerable.Range(0, N).All(i => sets.Connected(0, i)));
    });

    // ---- grid ----

    [Fact]
    public void Grid_distances()
    {
        Assert.Equal(1, Routes.GridDistance(["SE"]));
        Assert.Equal(-1, Routes.GridDistance(["S#E"]));
        Assert.Equal(6, Routes.GridDistance(["S..", "##.", "E.."]));
        Assert.Equal(3, Routes.GridDistance(["#S.", "...", "E.#"]));
        Assert.ThrowsAny<ArgumentException>(() => Routes.GridDistance(["S.."]));
        Assert.ThrowsAny<ArgumentException>(() => Routes.GridDistance(["..E"]));
        Assert.ThrowsAny<ArgumentException>(() => Routes.GridDistance([]));
    }

    [Fact]
    public void A_large_maze_is_one_bfs()
    {
        const int Size = 2_000;
        var open = new string('.', Size);
        var wall = new string('#', Size - 1);
        string[] pattern = [open, $"{wall}.", open, $".{wall}"];
        string[] rows = [.. Enumerable.Range(0, Size).Select(i => pattern[i % 4])];
        rows[0] = $"S{open[1..]}";
        rows[Size - 2] = $"{open[1..]}E"; // the end of a long snake
        Limit.Within(Seconds, () => Assert.Equal(Size * (Size - 1) / 2 - 1, Routes.GridDistance(rows)));
    }

    // ---- shortest paths ----

    /// <summary>Slow and simple.</summary>
    private static long[] BellmanFord(int n, Edge[] edges, int source)
    {
        const long Far = 1_000_000;
        var distance = Enumerable.Repeat(Far, n).ToArray();
        distance[source] = 0;
        for (var round = 0; round < n; round++)
        {
            foreach (var (from, to, weight) in edges)
            {
                distance[to] = Math.Min(distance[to], distance[from] + weight);
            }
        }
        return [.. distance.Select(d => d >= Far ? -1 : d)];
    }

    [Fact]
    public void Distances_and_paths_match_bellman_ford()
    {
        var random = new Random(42);
        for (var round = 0; round < 300; round++)
        {
            var n = random.Next(1, 10);
            var edges = RandomEdges(random, n, random.Next(20), 9);
            var (source, target) = (random.Next(n), random.Next(n));
            var expected = BellmanFord(n, edges, source);
            Assert.Equal(expected, Routes.ShortestDistances(n, edges, source));
            var path = Routes.ShortestPath(n, edges, source, target);
            if (expected[target] < 0)
            {
                Assert.Empty(path);
                continue;
            }
            Assert.Equal((source, target), (path[0], path[^1]));
            var cost = path.Zip(path.Skip(1)).Sum(step => // Min fails when a step has no edge
                edges.Where(e => (e.From, e.To) == step).Min(e => (long)e.Weight));
            Assert.Equal(expected[target], cost);
        }
        Assert.Equal([3], Routes.ShortestPath(5, [], 3, 3));
        Assert.ThrowsAny<ArgumentException>(() => Routes.ShortestDistances(2, [new Edge(0, 1, -1)], 0));
    }

    [Fact]
    public void Dijkstra_handles_a_large_graph()
    {
        const int N = 200_000;
        var random = new Random(43);
        Edge[] edges =
        [
            .. Enumerable.Range(0, N - 1).Select(i => new Edge(i, i + 1, 1_000)), // a slow road through everything
            .. RandomEdges(random, N, 800_000, 100_000),
        ];
        Limit.Within(Seconds, () =>
        {
            var distances = Routes.ShortestDistances(N, edges, 0);
            Assert.Equal(0, distances[0]);
            Assert.True(distances.Zip(distances.Skip(1)).All(d => d.Second >= 0 && d.Second <= d.First + 1_000));
        });
        Limit.Within(Seconds, () =>
        {
            var path = Routes.ShortestPath(N, edges, 0, N - 1);
            Assert.Equal((0, N - 1), (path[0], path[^1]));
        });
    }

    // ---- spanning trees ----

    /// <summary>Prim on a list of edges: O(n × edges), fine for small graphs.</summary>
    private static long SlowSpanningTree(int n, Edge[] edges)
    {
        var reached = new HashSet<int> { 0 };
        var total = 0L;
        while (reached.Count < n)
        {
            var leaving = edges.Where(e => reached.Contains(e.From) != reached.Contains(e.To)).ToList();
            if (leaving.Count == 0)
            {
                return -1;
            }
            var cheapest = leaving.MinBy(e => e.Weight);
            reached.UnionWith([cheapest.From, cheapest.To]);
            total += cheapest.Weight;
        }
        return total;
    }

    [Fact]
    public void Spanning_trees_match_prim()
    {
        var random = new Random(44);
        for (var round = 0; round < 300; round++)
        {
            var n = random.Next(1, 10);
            var edges = RandomEdges(random, n, random.Next(25), 20);
            Edge[] before = [.. edges];
            Assert.Equal(SlowSpanningTree(n, edges), Routes.MinimumSpanningTree(n, edges));
            Assert.Equal(before, edges);
        }
        Assert.Equal(0, Routes.MinimumSpanningTree(0, []));
        Assert.Equal(-1, Routes.MinimumSpanningTree(2, []));
        Assert.ThrowsAny<ArgumentException>(() => Routes.MinimumSpanningTree(2, [new Edge(0, 1, -1)]));
    }

    [Fact]
    public void Kruskal_handles_a_large_graph()
    {
        const int N = 200_000;
        var random = new Random(45);
        Edge[] edges =
        [
            .. Enumerable.Range(1, N - 1).Select(i => new Edge(i, random.Next(i), 1_000_000)),
            .. RandomEdges(random, N, 800_000, 999_999),
        ];
        Limit.Within(Seconds, () => Assert.InRange(Routes.MinimumSpanningTree(N, edges), 1, 1_000_000L * (N - 1) - 1));
    }
}
