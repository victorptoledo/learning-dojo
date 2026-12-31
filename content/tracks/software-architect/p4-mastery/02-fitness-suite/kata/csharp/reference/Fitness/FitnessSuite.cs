namespace Dojo.Fitness;

/// <summary>The suite the build runs: namespace cycles, and namespaces far from the main sequence.</summary>
public static class FitnessSuite
{
    public static IReadOnlyList<string> Violations(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph, IReadOnlySet<string> abstractTypes)
    {
        var cycles = Cycles.Find(ClassGraph.NamespaceDependencies(graph))
            .Select(cycle => $"cycle: {string.Join(", ", cycle)}");
        var far =
            from metrics in Metrics.Of(graph, abstractTypes).Values
            where metrics.Distance > 0.7
            select FormattableString.Invariant($"main sequence: {metrics.Namespace} D={metrics.Distance:F2}");
        return [.. cycles.Concat(far).Order(StringComparer.Ordinal)];
    }
}
