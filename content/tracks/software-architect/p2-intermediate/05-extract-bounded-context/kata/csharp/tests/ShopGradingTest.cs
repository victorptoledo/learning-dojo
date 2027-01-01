using Dojo.Shop.Sales;
using Dojo.Shop.Warehouse.Api;
using Dojo.Shop.Warehouse;
using Dojo.Shop;
using Xunit;

namespace Dojo.Tests;

public class ShopGradingTest
{
    private readonly App shop = App.Create(
        new Shop.Catalog.Product
        {
            Sku = "mug", Name = "Mug", Description = "A mug", PriceCents = 800, WeightGrams = 350, BinLocation = "A-1", StockOnHand = 5,
        },
        new Shop.Catalog.Product
        {
            Sku = "vase", Name = "Vase", Description = "Old vase", PriceCents = 3000, Discontinued = true, WeightGrams = 900, BinLocation = "B-7", StockOnHand = 4,
        });

    private sealed class FakeStock : IStock
    {
        public List<string> Asked { get; } = [];

        public bool Reserve(string sku, int quantity)
        {
            Asked.Add($"{sku} x{quantity}");
            return true;
        }
    }

    [Fact]
    public void QuotesAndRepricingStayInSales()
    {
        Assert.Equal(new Quote("mug", 3, 2400), shop.Sales.Quote("mug", 3));
        shop.Sales.Reprice("mug", 900);
        Assert.Equal(new Quote("mug", 3, 2700), shop.Sales.Quote("mug", 3));
        Assert.Equal(5, shop.Warehouse.Stock("mug"));
    }

    [Fact]
    public void TheLegacyProductsAreSplitIntoBothContexts()
    {
        Assert.Equal("A-1", shop.Warehouse.PickLocation("mug"));
        Assert.Equal("B-7", shop.Warehouse.PickLocation("vase"));
        Assert.Equal(4, shop.Warehouse.Stock("vase"));
    }

    [Fact]
    public void AnOrderReservesStock()
    {
        Assert.Equal(new Order("o-1", "mug", 5, 4000), shop.Sales.PlaceOrder("o-1", "mug", 5));
        Assert.Equal(0, shop.Warehouse.Stock("mug"));
        var error = Assert.Throws<InvalidOperationException>(() => shop.Sales.PlaceOrder("o-2", "mug", 1));
        Assert.Equal("out of stock: mug", error.Message);
    }

    [Fact]
    public void ReceivingRaisesStock()
    {
        shop.Warehouse.Receive("mug", 10);
        Assert.Equal(15, shop.Warehouse.Stock("mug"));
        Assert.ThrowsAny<ArgumentException>(() => shop.Warehouse.Receive("mug", 0));
        Assert.ThrowsAny<ArgumentException>(() => shop.Warehouse.Receive("nope", 1));
    }

    [Fact]
    public void BadOrdersTouchNoStock()
    {
        var error = Assert.Throws<InvalidOperationException>(() => shop.Sales.PlaceOrder("o-3", "vase", 1));
        Assert.Equal("not for sale: vase", error.Message);
        Assert.ThrowsAny<ArgumentException>(() => shop.Sales.PlaceOrder("o-4", "nope", 1));
        Assert.ThrowsAny<ArgumentException>(() => shop.Sales.PlaceOrder("o-5", "mug", 0));
        Assert.Equal(4, shop.Warehouse.Stock("vase"));
        Assert.Equal(5, shop.Warehouse.Stock("mug"));
    }

    [Fact]
    public void SalesWorksWithAnyStock()
    {
        var products = new Products();
        products.Save(new Shop.Sales.Product("pen", "Pen", 150, false));
        var stock = new FakeStock();
        Assert.Equal(new Order("o-1", "pen", 4, 600), new SalesService(products, stock).PlaceOrder("o-1", "pen", 4));
        Assert.Equal(["pen x4"], stock.Asked);
    }

    [Fact]
    public void ReserveRefusesWithoutChangingAnything()
    {
        var items = new StockItems();
        items.Save(new StockItem("pen", 10, "C-2", 3));
        var warehouse = new WarehouseService(items);
        Assert.False(warehouse.Reserve("pen", 4));
        Assert.False(warehouse.Reserve("nope", 1));
        Assert.Equal(3, warehouse.Stock("pen"));
        Assert.True(warehouse.Reserve("pen", 3));
        Assert.Equal(new StockItem("pen", 10, "C-2", 0), items.Find("pen"));
    }
}
