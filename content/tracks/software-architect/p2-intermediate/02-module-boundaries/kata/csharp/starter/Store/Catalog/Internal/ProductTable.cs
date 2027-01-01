namespace Dojo.Store.Catalog.Internal;

/// <summary>A row of the catalogue's own table. Do not change it.</summary>
public sealed record ProductRow(string Sku, string Title, long PriceCents, int WeightGrams, string SupplierCode);

/// <summary>The catalogue's table. Do not change it.</summary>
public sealed class ProductTable(IEnumerable<ProductRow> products)
{
    private readonly Dictionary<string, ProductRow> rows = products.ToDictionary(row => row.Sku);

    public ProductRow? Find(string sku) => rows.GetValueOrDefault(sku);
}
