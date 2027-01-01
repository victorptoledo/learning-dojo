using Dojo.Store.Catalog.Api;
using Dojo.Store.Catalog.Internal;
using Dojo.Store.Orders.Api;
using Dojo.Store.Orders.Internal;
using Dojo.Store.Shipping.Api;
using Dojo.Store.Shipping.Internal;

namespace Dojo.Store;

/// <summary>
/// The wired store, as other code sees it: three apis. Create is the composition root: it may know
/// every module's internals, nothing else may.
/// </summary>
public sealed record App(ICatalog Catalog, IOrders Orders, IShipping Shipping)
{
    public static App Create(params IReadOnlyList<ProductRow> products)
    {
        var table = new ProductTable(products);
        var orderStore = new OrderStore();
        var shipping = new ShippingService(orderStore);
        return new App(new CatalogService(table), new OrderService(table, orderStore, shipping), shipping);
    }
}
