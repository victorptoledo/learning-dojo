using Dojo.Shop.Warehouse;
using Xunit;

namespace Dojo.Tests;

public class ContextsGradingTest
{
    private static IEnumerable<string> Uses(string user, Func<string, bool> forbidden)
    {
        var graph = GradingGraph.Scan("Dojo.Shop");
        Assert.True(graph.ContainsKey("Dojo.Shop.Sales.SalesService"), "the scan found no shop types");
        return
            from entry in graph
            where entry.Key.StartsWith(user)
            from target in entry.Value
            where forbidden(target)
            select $"{entry.Key} -> {target}";
    }

    [Fact]
    public void Structure_SalesUsesOnlyTheWarehouseApi() => Assert.Empty(Uses(
        "Dojo.Shop.Sales.",
        used => used.StartsWith("Dojo.Shop.Catalog.")
            || (used.StartsWith("Dojo.Shop.Warehouse.") && !used.StartsWith("Dojo.Shop.Warehouse.Api."))));

    [Fact]
    public void Structure_TheWarehouseUsesNeitherSalesNorTheLegacyCatalog() => Assert.Empty(Uses(
        "Dojo.Shop.Warehouse.", used => used.StartsWith("Dojo.Shop.Catalog.") || used.StartsWith("Dojo.Shop.Sales.")));

    [Fact]
    public void EachContextHasItsOwnModel()
    {
        Assert.Equal(["Sku", "Name", "PriceCents", "Discontinued"], typeof(Shop.Sales.Product).GetProperties().Select(p => p.Name));
        Assert.Equal(["Sku", "WeightGrams", "Bin", "OnHand"], typeof(StockItem).GetProperties().Select(p => p.Name));
    }
}
