namespace Dojo.Fitness;

/// <summary>The boundary rule of a modular monolith, over the graph ClassGraph.Scan returns.</summary>
public static class ModuleRules
{
    /// <summary>Every use that crosses a module boundary other than through an api, in ordinal order.</summary>
    public static IReadOnlyList<string> Violations(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph, string root, params IReadOnlyCollection<string> modules)
    {
        string? HomeOf(string type) => modules.Select(name => $"{root}.{name}.").FirstOrDefault(home => IsIn(type, home));

        bool IsForbidden(string type, string used) => (HomeOf(type), HomeOf(used)) switch
        {
            (null, _) or (_, null) => false,
            var (ours, theirs) when ours != theirs => !IsIn(used, theirs + "Api."),
            var (ours, _) => IsIn(type, ours + "Api.") && IsIn(used, ours + "Internal."),
        };

        var found =
            from entry in graph
            from used in entry.Value
            where IsForbidden(entry.Key, used)
            select $"{entry.Key} -> {used}";
        return [.. found.Order(StringComparer.Ordinal)];
    }

    private static bool IsIn(string type, string prefix) => type.StartsWith(prefix, StringComparison.Ordinal);
}
