namespace Dojo.Fitness;

/// <summary>The dependency rule of a hexagon, as code over the graph ClassGraph.Scan returns.</summary>
public static class HexagonalRules
{
    /// <summary>Every forbidden use under <paramref name="root"/>, as "from -> to" lines in ordinal order.</summary>
    public static IReadOnlyList<string> Violations(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph, string root)
    {
        throw new NotImplementedException("todo write the three rules");
    }
}
