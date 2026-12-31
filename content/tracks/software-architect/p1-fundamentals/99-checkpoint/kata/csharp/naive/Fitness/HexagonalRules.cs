namespace Dojo.Fitness;

/// <summary>The dependency rule of a hexagon, as code over the graph ClassGraph.Scan returns.</summary>
public static class HexagonalRules
{
    /// <summary>Every forbidden use under <paramref name="root"/>, as "from -> to" lines in ordinal order.</summary>
    public static IReadOnlyList<string> Violations(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph, string root)
    {
        var found =
            from entry in graph
            from used in entry.Value
            where IsForbidden(entry.Key, used, root)
            select $"{entry.Key} -> {used}";
        return [.. found.Order(StringComparer.Ordinal)];
    }

    private static bool IsForbidden(string type, string used, string root)
    {
        var inDomain = IsIn(type, $"{root}.Domain");
        if (!inDomain && !IsIn(type, $"{root}.Application"))
        {
            return false;
        }

        return used == "ambient"
            || IsIn(used, $"{root}.Adapters")
            || ClassGraph.NamespaceOf(used) == root
            || inDomain && IsIn(used, $"{root}.Application");
    }

    private static bool IsIn(string type, string name) => type.StartsWith(name + ".", StringComparison.Ordinal);
}
