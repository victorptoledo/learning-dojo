using Dojo.Shop.Sales;
using Dojo.Shop;
using Xunit;

namespace Dojo.Tests;

public class ShopTest
{
    [Fact]
    public void AnOrderTakesStockFromTheWarehouse()
    {
        var shop = App.Create(new Shop.Catalog.Product
        {
            Sku = "mug", Name = "Mug", Description = "A mug", PriceCents = 800, WeightGrams = 350, BinLocation = "A-1", StockOnHand = 5,
        });
        Assert.Equal(new Order("o-1", "mug", 2, 1600), shop.Sales.PlaceOrder("o-1", "mug", 2));
        Assert.Equal(3, shop.Warehouse.Stock("mug"));
    }
}
