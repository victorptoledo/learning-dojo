namespace Dojo.Fitness;

/// <summary>The boundary rule of a modular monolith, over the graph ClassGraph.Scan returns.</summary>
public static class ModuleRules
{
    /// <summary>Every use that crosses a module boundary other than through an api, in ordinal order.</summary>
    public static IReadOnlyList<string> Violations(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph, string root, params IReadOnlyCollection<string> modules)
    {
        throw new NotImplementedException("todo write the module boundary rule");
    }
}
