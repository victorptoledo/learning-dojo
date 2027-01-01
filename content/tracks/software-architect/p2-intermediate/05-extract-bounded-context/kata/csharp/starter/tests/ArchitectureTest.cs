using Dojo.Fitness;
using Xunit;

namespace Dojo.Tests;

public class ArchitectureTest
{
    /// <summary>The uses in the shop from one namespace to another.</summary>
    private static IEnumerable<string> Uses(string user, string used) =>
        from entry in ClassGraph.Scan("Dojo.Shop")
        where entry.Key.StartsWith(user)
        from target in entry.Value
        where target.StartsWith(used)
        select $"{entry.Key} -> {target}";

    [Fact]
    public void Structure_NoContextUsesTheLegacyCatalog()
    {
        Assert.Empty(Uses("Dojo.Shop.Sales.", "Dojo.Shop.Catalog."));
        Assert.Empty(Uses("Dojo.Shop.Warehouse.", "Dojo.Shop.Catalog."));
    }

    [Fact]
    public void Structure_TheWarehouseKnowsNothingOfSales() =>
        Assert.Empty(Uses("Dojo.Shop.Warehouse.", "Dojo.Shop.Sales."));
}
