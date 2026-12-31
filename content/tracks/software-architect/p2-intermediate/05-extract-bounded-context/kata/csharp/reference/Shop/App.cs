using Dojo.Shop.Sales;
using Dojo.Shop.Warehouse;

namespace Dojo.Shop;

/// <summary>The wired shop. Create is the composition root.</summary>
public sealed record App(SalesService Sales, WarehouseService Warehouse)
{
    public static App Create(params IEnumerable<Catalog.Product> legacy)
    {
        var products = new Products();
        var items = new StockItems();
        foreach (var old in legacy)
        {
            products.Save(new Sales.Product(old.Sku, old.Name, old.PriceCents, old.Discontinued));
            items.Save(new StockItem(old.Sku, old.WeightGrams, old.BinLocation, old.StockOnHand));
        }

        var warehouse = new WarehouseService(items);
        return new App(new SalesService(products, warehouse), warehouse);
    }
}
