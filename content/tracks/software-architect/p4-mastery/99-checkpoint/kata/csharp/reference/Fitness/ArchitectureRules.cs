namespace Dojo.Fitness;

/// <summary>The shop's fitness functions: see the README for the three rules.</summary>
public static class ArchitectureRules
{
    /// <summary>Every violation in a graph from <see cref="ClassGraph.Scan"/>, in ordinal order.</summary>
    public static IReadOnlyList<string> Violations(IReadOnlyDictionary<string, IReadOnlySet<string>> graph)
    {
        const string pricing = "Dojo.Shop.Pricing";
        var found =
            from entry in graph
            let type = entry.Key
            let isRoot = ClassGraph.NamespaceOf(type) == "Dojo.Shop"
            from target in entry.Value
            from rule in new (string Name, bool Broken)[]
            {
                ("legacy", !isRoot && !IsIn(type, $"{pricing}.Legacy") && IsIn(target, "Dojo.Legacy")),
                ("modern", IsIn(type, $"{pricing}.Modern")
                    && (IsIn(target, $"{pricing}.Legacy") || IsIn(target, $"{pricing}.Migration"))),
                ("api", !isRoot && !IsIn(type, pricing) && IsIn(target, pricing) && !IsIn(target, $"{pricing}.Api")),
            }
            where rule.Broken
            select $"{rule.Name}: {type} -> {target}";
        return [.. found.Order(StringComparer.Ordinal)];
    }

    private static bool IsIn(string type, string name) => type.StartsWith(name + ".", StringComparison.Ordinal);
}
