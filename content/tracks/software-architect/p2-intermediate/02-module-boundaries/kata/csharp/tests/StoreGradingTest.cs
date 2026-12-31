using Dojo.Store.Catalog.Api;
using Dojo.Store.Catalog.Internal;
using Dojo.Store.Orders.Api;
using Dojo.Store.Shipping.Api;
using Dojo.Store;
using Xunit;

namespace Dojo.Tests;

public class StoreGradingTest
{
    private static readonly string[] Modules = ["Catalog", "Orders", "Shipping"];

    private readonly App store = App.Create(
        new ProductRow("pen", "Pen", 150, 20, "S-1"),
        new ProductRow("lamp", "Desk lamp", 3500, 1900, "S-2"),
        new ProductRow("desk", "Desk", 25_000, 19_000, "S-3"));

    private OrderConfirmation Place(string orderId, params (string Sku, int Quantity)[] lines) =>
        store.Orders.Place(orderId, lines.ToDictionary(line => line.Sku, line => line.Quantity));

    [Fact]
    public void Structure_TheStoreKeepsItsBoundaries()
    {
        var graph = GradingGraph.Scan("Dojo.Store");
        Assert.True(graph.ContainsKey("Dojo.Store.Orders.Internal.OrderService"), "the scan found no store types");
        var bad =
            from entry in graph
            from used in entry.Value
            let here = Modules.FirstOrDefault(name => entry.Key.StartsWith($"Dojo.Store.{name}."))
            let there = Modules.FirstOrDefault(name => used.StartsWith($"Dojo.Store.{name}."))
            where here is not null && there is not null && !used.StartsWith($"Dojo.Store.{there}.Api.")
            where here != there || entry.Key.StartsWith($"Dojo.Store.{here}.Api.")
            select $"{entry.Key} -> {used}";
        Assert.Empty(bad);
    }

    [Fact]
    public void TheCatalogPublishesViews()
    {
        Assert.Equal(new ProductView("lamp", "Desk lamp", 3500, 1900), store.Catalog.Product("lamp"));
        Assert.Null(store.Catalog.Product("nope"));
    }

    [Fact]
    public void ShippingWorksThroughItsApiAlone()
    {
        Assert.Equal(new Shipment("x", "letter", 450), store.Shipping.Ship("x", 2000));
        Assert.Equal(new Shipment("y", "parcel", 900), store.Shipping.Ship("y", 2001));
        Assert.Equal(new Shipment("z", "parcel", 900), store.Shipping.Ship("z", 20_000));
        Assert.Equal(new Shipment("w", "freight", 4000), store.Shipping.Ship("w", 20_001));
        Assert.Equal(4, store.Shipping.Shipments().Count);
    }

    [Fact]
    public void OrdersAddUpGoodsAndWeight()
    {
        Assert.Equal(new OrderConfirmation("o-1", 5000, "parcel", 900), Place("o-1", ("pen", 10), ("lamp", 1)));
        Assert.Equal([new Shipment("o-1", "parcel", 900)], store.Shipping.Shipments());
    }

    [Fact]
    public void AHeavyOrderGoesByFreight() =>
        Assert.Equal(new OrderConfirmation("o-2", 50_000, "freight", 4000), Place("o-2", ("desk", 2)));

    [Fact]
    public void BadOrdersShipNothing()
    {
        var unknown = Assert.ThrowsAny<ArgumentException>(() => Place("o-3", ("pen", 1), ("nope", 1)));
        Assert.Equal("unknown sku nope", unknown.Message);
        Assert.ThrowsAny<ArgumentException>(() => Place("o-4", ("pen", 0)));
        Assert.Empty(store.Shipping.Shipments());
    }
}
