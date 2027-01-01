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
        throw new NotImplementedException("todo list the forbidden uses");
    }
}
