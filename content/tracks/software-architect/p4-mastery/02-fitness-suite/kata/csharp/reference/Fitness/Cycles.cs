namespace Dojo.Fitness;

/// <summary>Namespace cycles: groups of namespaces that all reach each other.</summary>
public static class Cycles
{
    public static IReadOnlyList<IReadOnlyList<string>> Find(IReadOnlyDictionary<string, IReadOnlySet<string>> namespaces)
    {
        var reach = namespaces.Keys.ToDictionary(name => name, name => Reachable(namespaces, name));
        var grouped = new HashSet<string>();
        var cycles = new List<IReadOnlyList<string>>();
        foreach (var name in namespaces.Keys.Order(StringComparer.Ordinal).Where(name => !grouped.Contains(name)))
        {
            var others = reach[name]
                .Where(other => other != name && reach.TryGetValue(other, out var back) && back.Contains(name))
                .ToList();
            grouped.UnionWith(others);
            if (others.Count > 0)
            {
                cycles.Add([.. others.Append(name).Order(StringComparer.Ordinal)]);
            }
        }

        return cycles;
    }

    private static HashSet<string> Reachable(IReadOnlyDictionary<string, IReadOnlySet<string>> graph, string start)
    {
        var seen = new HashSet<string>();
        var todo = new Stack<string>([start]);
        while (todo.TryPop(out var next))
        {
            foreach (var used in graph.GetValueOrDefault(next)?.Where(seen.Add).ToList() ?? [])
            {
                todo.Push(used);
            }
        }

        return seen;
    }
}
