using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class ArchitectureTest
{
    /// <summary>The uses in the travel app from one namespace to another.</summary>
    private static IEnumerable<string> Uses(string user, string used) =>
        from entry in ClassGraph.Scan("Dojo.Travel")
        where entry.Key.StartsWith(user)
        from target in entry.Value
        where target.StartsWith(used)
        select $"{entry.Key} -> {target}";

    [Fact]
    public void Structure_TheDomainDoesNotKnowTheMessages() =>
        Assert.Empty(Uses("Dojo.Travel.Domain.", "Dojo.Travel.Messaging."));

    [Fact]
    public void Structure_TheSagaDoesNotKnowTheAdapters() =>
        Assert.Empty(Uses("Dojo.Travel.Application.", "Dojo.Travel.Adapters."));
}
