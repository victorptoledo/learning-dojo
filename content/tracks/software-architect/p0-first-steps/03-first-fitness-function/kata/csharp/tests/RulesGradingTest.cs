using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class RulesGradingTest
{
    private static Dictionary<string, IReadOnlySet<string>> Graph(params (string Type, string[] Uses)[] entries) =>
        entries.ToDictionary(entry => entry.Type, entry => (IReadOnlySet<string>)entry.Uses.ToHashSet());

    [Fact]
    public void ACleanGraphHasNoViolations() => Assert.Empty(Rules.Violations(
        Graph(("A.Domain.Order", ["A.Domain.Line", "System.String"]), ("A.Infra.Table", ["A.Domain.Order"])),
        "A.Domain", "A.Infra"));

    [Fact]
    public void EveryForbiddenUseIsListedSorted() => Assert.Equal(
        ["A.Domain.Order -> A.Infra.Row", "A.Domain.Price -> A.App.Checkout", "A.Domain.Price -> A.Infra.Fx"],
        Rules.Violations(
            Graph(("A.Domain.Price", ["A.Infra.Fx", "A.App.Checkout"]), ("A.Domain.Order", ["A.Infra.Row", "A.Domain.Line"])),
            "A.Domain", "A.Infra", "A.App"));

    [Fact]
    public void OverlappingForbiddenNamespacesListAUseOnce() => Assert.Equal(
        ["A.Domain.Order -> A.Infra.Db.Row"],
        Rules.Violations(Graph(("A.Domain.Order", ["A.Infra.Db.Row"])), "A.Domain", "A.Infra", "A.Infra.Db"));

    [Fact]
    public void NestedNamespacesOfBothSidesCount() => Assert.Equal(
        ["A.Domain.Pricing.Tax -> A.Infra.Http.Client"],
        Rules.Violations(Graph(("A.Domain.Pricing.Tax", ["A.Infra.Http.Client"])), "A.Domain", "A.Infra"));

    [Fact]
    public void ANamespaceWithALongerNameIsNotNested() => Assert.Empty(Rules.Violations(
        Graph(("A.Domain.Order", ["A.Infrastructure.Row"]), ("A.DomainX.Thing", ["A.Infra.Row"])),
        "A.Domain", "A.Infra"));

    [Fact]
    public void TypesOutsideTheRuledNamespaceMayUseAnything() => Assert.Empty(Rules.Violations(
        Graph(("A.App", ["A.Infra.Row", "A.Domain.Order"]), ("A.Infra.Row", ["A.Domain.Order"])),
        "A.Domain", "A.Infra"));
}
