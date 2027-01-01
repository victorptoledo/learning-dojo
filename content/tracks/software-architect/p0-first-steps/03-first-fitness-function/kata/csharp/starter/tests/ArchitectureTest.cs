using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class ArchitectureTest
{
    [Fact]
    public void Structure_TheDomainUsesNothingFromApplicationOrInfra() =>
        Assert.Empty(Rules.Violations(
            ClassGraph.Scan("Dojo.Shop"), "Dojo.Shop.Domain", "Dojo.Shop.Application", "Dojo.Shop.Infra"));

    [Fact]
    public void ARuleFindsUsesOfANestedNamespace()
    {
        var graph = new Dictionary<string, IReadOnlySet<string>>
        {
            ["A.Domain.Order"] = new HashSet<string> { "A.Infra.Db.Row", "System.String" },
            ["A.Infra.Db.Row"] = new HashSet<string>(),
        };
        Assert.Equal(["A.Domain.Order -> A.Infra.Db.Row"], Rules.Violations(graph, "A.Domain", "A.Infra"));
    }
}
