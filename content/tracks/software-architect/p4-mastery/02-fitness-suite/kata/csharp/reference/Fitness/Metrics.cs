namespace Dojo.Fitness;

/// <summary>Robert C. Martin's metrics, per namespace.</summary>
public static class Metrics
{
    public static IReadOnlyDictionary<string, NamespaceMetrics> Of(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph, IReadOnlySet<string> abstractTypes)
    {
        var result = new SortedDictionary<string, NamespaceMetrics>(StringComparer.Ordinal);
        foreach (var types in graph.Keys.GroupBy(ClassGraph.NamespaceOf))
        {
            result[types.Key] = Measure(types.Key, types.ToHashSet(), graph, abstractTypes);
        }

        return result;
    }

    private static NamespaceMetrics Measure(
        string name,
        HashSet<string> inside,
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph,
        IReadOnlySet<string> abstractTypes)
    {
        var afferent = graph.Count(entry => !inside.Contains(entry.Key) && entry.Value.Overlaps(inside));
        var efferent = inside.SelectMany(type => graph[type]).Distinct()
            .Count(used => graph.ContainsKey(used) && !inside.Contains(used));
        var instability = efferent == 0 ? 0 : (double)efferent / (afferent + efferent);
        var abstractness = (double)inside.Count(abstractTypes.Contains) / inside.Count;
        var distance = Math.Abs(abstractness + instability - 1);
        return new NamespaceMetrics(name, afferent, efferent, instability, abstractness, distance);
    }
}
