namespace Dojo.Fitness;

/// <summary>Architectural rules written as code, over the graph that ClassGraph.Scan returns.</summary>
public static class Rules
{
    /// <summary>
    /// The uses that break "types in <paramref name="fromNamespace"/> use nothing in the
    /// <paramref name="forbiddenNamespaces"/>", as "from -> to" lines, in ordinal order and
    /// without duplicates.
    /// </summary>
    public static IReadOnlyList<string> Violations(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph,
        string fromNamespace,
        params IReadOnlyCollection<string> forbiddenNamespaces)
    {
        var found =
            from entry in graph
            where IsIn(entry.Key, fromNamespace)
            from used in entry.Value
            where forbiddenNamespaces.Any(name => IsIn(used, name))
            select $"{entry.Key} -> {used}";
        return [.. found.Order(StringComparer.Ordinal)];
    }

    private static bool IsIn(string typeName, string name) =>
        typeName.StartsWith(name + ".", StringComparison.Ordinal);
}
