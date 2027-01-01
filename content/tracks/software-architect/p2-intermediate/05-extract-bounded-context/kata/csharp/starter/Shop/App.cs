using Dojo.Shop.Catalog;
using Dojo.Shop.Sales;
using Dojo.Shop.Warehouse;

namespace Dojo.Shop;

/// <summary>The wired shop. Create is the composition root.</summary>
public sealed record App(SalesService Sales, WarehouseService Warehouse)
{
    public static App Create(params IEnumerable<Catalog.Product> legacy)
    {
        var repository = new ProductRepository();
        foreach (var product in legacy)
        {
            repository.Save(product);
        }

        return new App(new SalesService(repository), new WarehouseService(repository));
    }
}
