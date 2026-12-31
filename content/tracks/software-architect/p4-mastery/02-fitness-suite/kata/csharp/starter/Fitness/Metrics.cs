namespace Dojo.Fitness;

/// <summary>Robert C. Martin's metrics, per namespace.</summary>
public static class Metrics
{
    public static IReadOnlyDictionary<string, NamespaceMetrics> Of(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph, IReadOnlySet<string> abstractTypes)
    {
        throw new NotImplementedException("todo measure every namespace");
    }
}
