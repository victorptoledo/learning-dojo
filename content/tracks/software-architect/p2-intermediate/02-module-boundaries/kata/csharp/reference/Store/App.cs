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
        var catalog = new CatalogService(new ProductTable(products));
        var shipping = new ShippingService();
        return new App(catalog, new OrderService(catalog, shipping), shipping);
    }
}
