namespace Dojo.Shop.Sales;

/// <summary>Sales' own store.</summary>
public sealed class Products
{
    private readonly Dictionary<string, Product> products = [];

    public void Save(Product product) => products[product.Sku] = product;

    public Product? Find(string sku) => products.GetValueOrDefault(sku);
}
