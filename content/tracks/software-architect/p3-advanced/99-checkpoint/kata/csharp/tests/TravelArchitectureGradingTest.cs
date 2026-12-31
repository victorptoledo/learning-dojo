using Dojo.Travel.Domain;
using System.Reflection;
using Xunit;

namespace Dojo.Tests;

public class TravelArchitectureGradingTest
{
    /// <summary>The namespaces of the app that a namespace uses, itself excluded.</summary>
    private static string[] UsedBy(string part)
    {
        var graph = GradingGraph.Scan("Dojo.Travel");
        Assert.True(graph.ContainsKey("Dojo.Travel.Domain.Trip"), "the scan found no travel types");
        var used =
            from entry in graph
            where entry.Key.StartsWith($"Dojo.Travel.{part}.")
            from target in entry.Value
            where target.StartsWith("Dojo.Travel.")
            select target.Split('.')[2];
        return [.. used.Distinct().Where(name => name != part)];
    }

    [Fact]
    public void Structure_TheDomainUsesNothingElseOfTheApp() => Assert.Empty(UsedBy("Domain"));

    [Fact]
    public void Structure_TheMessagesKnowOnlyTheDomain() => Assert.Equal(["Domain"], UsedBy("Messaging"));

    [Fact]
    public void Structure_OnlyTheCompositionRootKnowsTheAdapters()
    {
        Assert.DoesNotContain("Adapters", UsedBy("Domain"));
        Assert.DoesNotContain("Adapters", UsedBy("Messaging"));
        Assert.DoesNotContain("Adapters", UsedBy("Application"));
    }

    [Fact]
    public void Structure_TheNamespacesHaveNoCycle()
    {
        var dependencies = GradingGraph.NamespaceDependencies(GradingGraph.Scan("Dojo.Travel"));
        foreach (var start in dependencies.Keys)
        {
            var seen = new HashSet<string>();
            var todo = new Stack<string>(dependencies[start]);
            while (todo.TryPop(out var next))
            {
                Assert.True(next != start, $"namespace cycle through {start}");
                if (seen.Add(next) && dependencies.TryGetValue(next, out var further))
                {
                    foreach (var name in further)
                    {
                        todo.Push(name);
                    }
                }
            }
        }
    }

    [Fact]
    public void TripHasNoWayInButItsCommands()
    {
        Assert.True(typeof(Trip).IsSealed, "Trip should be sealed");
        Assert.Empty(typeof(Trip).GetProperties().Where(p => p.SetMethod is { IsPublic: true }).Select(p => p.Name));
        Assert.Empty(typeof(Trip).GetFields(BindingFlags.Instance | BindingFlags.Public).Select(field => field.Name));
    }
}
