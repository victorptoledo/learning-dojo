using Dojo.Store.Catalog.Internal;
using Dojo.Store.Orders.Api;
using Dojo.Store;
using Xunit;

namespace Dojo.Tests;

public class StoreTest
{
    [Fact]
    public void ALightOrderGoesAsALetter()
    {
        var store = App.Create(new ProductRow("pen", "Pen", 150, 20, "S-1"));
        var confirmation = store.Orders.Place("o-1", new Dictionary<string, int> { ["pen"] = 3 });
        Assert.Equal(new OrderConfirmation("o-1", 450, "letter", 450), confirmation);
    }
}
