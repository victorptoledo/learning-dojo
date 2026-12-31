using Dojo.Store.Catalog.Api;

namespace Dojo.Store.Catalog.Internal;

/// <summary>Provides the catalogue's api over its own table.</summary>
public sealed class CatalogService(ProductTable table) : ICatalog
{
    public ProductView? Product(string sku) =>
        table.Find(sku) is { } row ? new ProductView(row.Sku, row.Title, row.PriceCents, row.WeightGrams) : null;
}
