using Dojo.Shop.Domain;
using Dojo.Shop.Infra;
using Dojo.Shop;
using Xunit;

namespace Dojo.Tests;

public class ShopTest
{
    [Fact]
    public void AnOrderInDollarsIsStoredInEuros()
    {
        var table = new OrderTable();
        var order = new Order("o-1", "USD", new OrderLine("book", 2, 1000));
        Assert.Equal(1840, App.PlaceOrder(table).Place(order));
        Assert.Equal([new OrderRow("o-1", 1, 1840)], table.All());
    }
}
