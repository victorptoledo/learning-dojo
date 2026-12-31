namespace Dojo.Fitness;

/// <summary>The suite the build runs: namespace cycles, and namespaces far from the main sequence.</summary>
public static class FitnessSuite
{
    public static IReadOnlyList<string> Violations(
        IReadOnlyDictionary<string, IReadOnlySet<string>> graph, IReadOnlySet<string> abstractTypes)
    {
        throw new NotImplementedException("todo run every fitness function");
    }
}
