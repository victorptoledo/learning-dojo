namespace Dojo.Shop.Catalog;

/// <summary>The shared store both services write to.</summary>
public sealed class ProductRepository
{
    private readonly Dictionary<string, Product> products = [];

    public void Save(Product product) => products[product.Sku] = product;

    public Product? Find(string sku) => products.GetValueOrDefault(sku);
}
